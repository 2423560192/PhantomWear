"""
Vectorizer client that uploads a bitmap, polls task status, and downloads
the generated vector file (EPS/SVG) from the external service.
"""
from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Optional

import requests
import urllib3
from requests.exceptions import ChunkedEncodingError
from urllib3.exceptions import IncompleteRead, ProtocolError

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class VectorizerError(RuntimeError):
    """Custom error for vectorizer client failures."""


class VectorizerClient:
    def __init__(self, base_url: str, verify: Optional[bool] = None):
        self.base_url = (base_url or "").rstrip("/") or "http://127.0.0.1:7090"
        self.session = requests.Session()

        if verify is None:
            verify_env = os.getenv("AI_SERVICE_VECTORIZE_VERIFY", "").strip().lower()
            verify = verify_env in ("1", "true", "yes")
        self.session.verify = verify

    def image_to_vector(
        self,
        image_path: str,
        fmt: str = "eps",
        save_path: Optional[str] = None,
        timeout: int = 120,
        poll_interval: int = 2,
    ) -> str:
        """
        Upload image -> poll status -> download vector file.

        Returns the saved path of the generated file.
        """
        fmt = (fmt or "eps").lower()
        if fmt not in ("eps", "svg"):
            fmt = "eps"

        path = Path(image_path)
        if not path.exists():
            raise VectorizerError("输入图片不存在")

        target_path = Path(save_path) if save_path else path.with_suffix(f".{fmt}")
        target_path.parent.mkdir(parents=True, exist_ok=True)

        task_id = self._upload(path, fmt)
        self._wait_for_task(task_id, timeout=timeout, poll_interval=poll_interval)
        self._download(task_id, target_path)
        return str(target_path)

    # --------------------------------------------------------------------- #
    # Internal helpers
    # --------------------------------------------------------------------- #
    def _upload(self, image_path: Path, fmt: str) -> str:
        with image_path.open("rb") as f:
            files = {"file": (image_path.name, f, "application/octet-stream")}
            data = {"format": fmt}
            resp = self.session.post(
                f"{self.base_url}/add_task",
                files=files,
                data=data,
                timeout=60,
            )
        if resp.status_code != 200:
            raise VectorizerError("服务异常，联系管理员")
        payload = resp.json()
        if payload.get("code") != 0:
            raise VectorizerError(payload.get("message") or "服务异常，联系管理员")
        task_id = payload.get("id") or payload.get("taskid")
        if not task_id:
            raise VectorizerError("服务异常，联系管理员")
        return task_id

    def _wait_for_task(self, task_id: str, timeout: int, poll_interval: int) -> None:
        start = time.time()
        while True:
            resp = self.session.get(
                f"{self.base_url}/try_get",
                params={"taskid": task_id},
                timeout=30,
            )
            if resp.status_code != 200:
                raise VectorizerError("服务异常，联系管理员")
            data = resp.json()
            code = data.get("code")
            if code == 0:
                return
            if code == -1:
                raise VectorizerError(data.get("message") or "服务异常，联系管理员")
            if time.time() - start > timeout:
                raise VectorizerError("任务超时，请稍后重试")
            time.sleep(max(1, poll_interval))

    def _download(self, task_id: str, save_path: Path, max_retries: int = 3) -> None:
        """
        下载矢量文件，支持重试机制以处理网络连接中断。
        
        Args:
            task_id: 任务ID
            save_path: 保存路径
            max_retries: 最大重试次数
        """
        last_error = None
        
        for attempt in range(max_retries):
            try:
                # 如果之前下载失败，删除不完整的文件
                if save_path.exists() and attempt > 0:
                    save_path.unlink()
                
                # 增加超时时间，大文件下载可能需要更长时间
                resp = self.session.get(
                    f"{self.base_url}/get_image",
                    params={"taskid": task_id},
                    stream=True,
                    timeout=300,  # 增加到300秒
                )
                
                if resp.status_code != 200:
                    raise VectorizerError("下载过程中服务器异常，请联系管理员")
                
                # 流式下载文件
                with save_path.open("wb") as f:
                    for chunk in resp.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                
                # 验证文件是否完整下载
                if save_path.exists() and save_path.stat().st_size > 0:
                    return  # 下载成功
                else:
                    raise VectorizerError("下载的文件为空")
                    
            except (ChunkedEncodingError, IncompleteRead, ProtocolError) as e:
                last_error = e
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 2  # 递增等待时间：2秒、4秒、6秒
                    time.sleep(wait_time)
                    continue
                else:
                    raise VectorizerError(
                        f"下载失败：网络连接中断（已重试{max_retries}次）。"
                        f"错误信息：{str(e)}"
                    )
            except Exception as e:
                # 其他异常直接抛出
                if save_path.exists():
                    save_path.unlink()  # 清理不完整的文件
                raise VectorizerError(f"下载失败：{str(e)}")
        
        # 如果所有重试都失败
        if last_error:
            raise VectorizerError(
                f"下载失败：网络连接中断（已重试{max_retries}次）。"
                f"最后错误：{str(last_error)}"
            )


