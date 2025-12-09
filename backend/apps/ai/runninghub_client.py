"""
RunningHub API 客户端
用于调用 RunningHub 工作流服务
"""
import os
import time
import logging
import mimetypes
import requests
from typing import Optional, Any, Tuple, Callable, List
from pydantic import BaseModel
from django.conf import settings

logger = logging.getLogger(__name__)


class UploadInfo(BaseModel):
    """上传信息模型"""
    fileName: str
    fileType: Optional[str] = None  # 有些返回可能缺这个字段


class CreateInfo(BaseModel):
    """创建任务信息模型"""
    taskId: str  # 创建的任务 ID，可用于查询状态或获取结果
    taskStatus: str  # 初始状态，可能为：QUEUED、RUNNING、FAILED
    clientId: Optional[str] = None  # 平台内部标识，用于排错，无需关注
    netWssUrl: Optional[str] = None  # WebSocket 地址（当前不稳定，不推荐使用）
    promptTips: Optional[Any] = None  # ComfyUI 校验信息（有时为对象/字符串/或 null），可用于识别配置异常节点


class RunHubResponse(BaseModel):
    """RunningHub API 响应模型"""
    code: int  # 状态码，0 表示成功
    msg: str  # 提示信息
    data: Any = None  # 数据对象：不同接口（upload/create/status/outputs）结构不一，放宽为 Any

    class Config:
        extra = 'allow'  # 允许添加额外字段


class RunningHubClient:
    """RunningHub API 客户端"""

    BASE_URL = 'https://www.runninghub.cn/task/openapi'

    def __init__(self, api_key: Optional[str] = None):
        """
        初始化客户端
        
        Args:
            api_key: API 密钥，如果不提供则从配置中读取
        """
        self.api_key = api_key or settings.AI_API_CONFIG.get('runninghub_token', '')
        if not self.api_key:
            raise ValueError('RunningHub API Key 未配置，请设置 RUNNINGHUB_TOKEN 环境变量')

        # 关闭系统代理（如 VPN 自动注入），避免影响公网可用性
        self.session = requests.Session()
        self.session.trust_env = False

    def _safe_post_json(
        self,
        url: str,
        *,
        json=None,
        data=None,
        files=None,
        headers=None,
        timeout=30,
        max_retries: int = 3,
        backoff_base: float = 1.0
    ) -> dict:
        """
        更稳健的 POST JSON：
        - 支持 timeout 为秒数或 (connect_timeout, read_timeout) 元组
        - 对 5xx 自动指数退避重试（1s, 2s, 4s ...），4xx 直接抛错
        - 打印可读的响应预览，便于定位非 JSON 返回
        """
        # 统一 headers（不覆盖调用方传入）
        _headers = {"Accept": "application/json"}
        if headers:
            _headers.update(headers)

        last_err = None
        for attempt in range(max_retries + 1):
            try:
                resp = self.session.post(
                    url,
                    json=json,
                    data=data,
                    files=files,
                    headers=_headers,
                    timeout=timeout,
                    proxies={'http': None, 'https': None}
                )

                # 非 2xx 先抛，触发 5xx 重试
                if not (200 <= resp.status_code < 300):
                    # 仅对 5xx 做重试；4xx 直接报错
                    if 500 <= resp.status_code < 600 and attempt < max_retries:
                        sleep_s = backoff_base * (2 ** attempt)
                        logger.warning(
                            f"[RunningHub] HTTP {resp.status_code} (server error), "
                            f"retry in {sleep_s:.1f}s: {url}"
                        )
                        time.sleep(sleep_s)
                        continue
                    text_preview = (resp.text or "")[:500]
                    raise RuntimeError(f"HTTP {resp.status_code}: {text_preview}")

                # 尝试解析 JSON
                try:
                    return resp.json()
                except ValueError:
                    text_preview = (resp.text or "")[:500]
                    raise RuntimeError(f"无法解析为 JSON，返回内容预览: {text_preview}")

            except (requests.exceptions.ReadTimeout, requests.exceptions.ConnectTimeout) as e:
                last_err = e
                # 连接 / 读超时重试
                if attempt < max_retries:
                    sleep_s = backoff_base * (2 ** attempt)
                    logger.warning(f"[RunningHub] Timeout, retry in {sleep_s:.1f}s: {url}")
                    time.sleep(sleep_s)
                    continue
                raise RuntimeError(f"请求超时: {e}") from e
            except requests.RequestException as e:
                # 连接类错误默认不重试（可按需放开）
                raise RuntimeError(f"请求失败: {e}") from e

        # 理论到不了这里
        if last_err:
            raise RuntimeError(f"请求失败: {last_err}") from last_err
        raise RuntimeError("未知错误")

    def _get_field(self, maybe_obj: Any, key: str, default: Any = None) -> Any:
        """
        通用安全取字段工具（兼容 dict / 对象）
        - 如果是 dict：返回 dict[key]（若无则 default）
        - 如果是对象：返回 getattr(obj, key, default)
        - 其它类型：返回 default
        """
        if isinstance(maybe_obj, dict):
            return maybe_obj.get(key, default)
        try:
            return getattr(maybe_obj, key)
        except Exception:
            return default

    def upload(self, img_path: str) -> RunHubResponse:
        """
        上传图片
        
        Args:
            img_path: 图片文件路径
            
        Returns:
            RunHubResponse: 上传响应，包含 fileName
        """
        if not os.path.isfile(img_path):
            raise FileNotFoundError(f"图片不存在：{img_path}")

        filename = os.path.basename(img_path)
        mime = mimetypes.guess_type(filename)[0] or 'image/png'
        form_data = {'apiKey': self.api_key, 'fileType': 'image'}
        url = f'{self.BASE_URL}/upload'

        with open(img_path, 'rb') as f:
            files = {'file': (filename, f, mime)}
            # ✅ 上传可能较慢：连接 15s，读取 180s；超时/5xx 自动重试
            response = self._safe_post_json(
                url,
                data=form_data,
                files=files,
                timeout=(15, 180),
                max_retries=3
            )
        return RunHubResponse.model_validate(response)

    def create(self, workflow_id: str, node_info_list: list[dict[str, str]]) -> RunHubResponse:
        """
        创建任务
        
        Args:
            workflow_id: 工作流 ID
            node_info_list: 节点信息列表，格式: [{'nodeId': '78', 'fieldName': 'image', 'fieldValue': '...'}, ...]
            
        Returns:
            RunHubResponse: 创建响应，包含 taskId
        """
        url = f'{self.BASE_URL}/create'
        json_data = {
            'apiKey': self.api_key,
            'workflowId': workflow_id,
            'nodeInfoList': node_info_list
        }
        # ✅ 创建也可能稍慢：连接 10s，读取 120s；重试 3 次
        response = self._safe_post_json(url, json=json_data, timeout=(10, 120), max_retries=3)
        return RunHubResponse.model_validate(response)

    def status(self, task_id: str) -> RunHubResponse:
        """
        查询任务状态
        
        Args:
            task_id: 任务 ID
            
        Returns:
            RunHubResponse: 状态响应，data 可能为 'QUEUED'、'RUNNING'、'FAILED'、'SUCCESS'
        """
        url = f'{self.BASE_URL}/status'
        payload = {'apiKey': self.api_key, 'taskId': task_id}
        # ✅ 查询应短：连接 5s，读取 20s；重试 3 次
        response = self._safe_post_json(url, json=payload, timeout=(5, 20), max_retries=3)
        return RunHubResponse.model_validate(response)

    def outputs(self, task_id: str) -> RunHubResponse:
        """
        获取任务输出结果
        
        Args:
            task_id: 任务 ID
            
        Returns:
            RunHubResponse: 输出响应，data 可能包含图片 URL
        """
        url = f'{self.BASE_URL}/outputs'
        payload = {'apiKey': self.api_key, 'taskId': task_id}
        # ✅ 结果拉取：连接 10s，读取 120s；重试 3 次
        response = self._safe_post_json(url, json=payload, timeout=(10, 120), max_retries=3)
        return RunHubResponse.model_validate(response)

    def _extract_first_image_url(self, outputs_data: Any) -> Optional[str]:
        """
        从 outputs 的 data 中提取首个图片 URL。
        兼容以下字段名：url / imageUrl / image_url / fileUrl / file_url / link
        兼容 data 为 list / dict / str 三种形态。
        """
        key_candidates = ('url', 'imageUrl', 'image_url', 'fileUrl', 'file_url', 'link')

        # data 是字符串：直接返回
        if isinstance(outputs_data, str):
            return outputs_data.strip() or None

        # data 是字典：直接在顶层找字段
        if isinstance(outputs_data, dict):
            for k in key_candidates:
                v = outputs_data.get(k)
                if isinstance(v, str) and v:
                    return v
            # 有时会嵌套在某个子对象里（不常见），做一次浅层遍历
            for v in outputs_data.values():
                if isinstance(v, dict):
                    for k in key_candidates:
                        vv = v.get(k)
                        if isinstance(vv, str) and vv:
                            return vv
            return None

        # data 是列表：遍历每一项找字段
        if isinstance(outputs_data, list):
            for item in outputs_data:
                if isinstance(item, dict):
                    for k in key_candidates:
                        v = item.get(k)
                        if isinstance(v, str) and v:
                            return v
            return None

        # 其它类型
        return None

    def _parse_task_state(self, res: RunHubResponse) -> Tuple[str, Optional[List[str]]]:
        """
        统一解析任务状态（兼容字符串/对象/字典）
        返回: (state_str, error_messages)
        """
        data = getattr(res, "data", None)

        if isinstance(data, str):
            return data, None

        state = self._get_field(data, "taskStatus")
        errs = self._get_field(data, "errorMessages")

        state_str = state or str(data)
        if isinstance(errs, list):
            return state_str, errs
        return state_str, None

    def extract_pattern(
        self,
        img_path: str,
        save_path: str,
        prompt: str = '',
        workflow_id: Optional[str] = None,
        status_callback: Optional[Callable[[str, str], None]] = None
    ) -> Tuple[bool, str]:
        """
        执行图案提取工作流
        
        Args:
            img_path: 输入图片路径
            save_path: 保存结果图片的路径
            prompt: 提示词（可选，有默认值）
            workflow_id: 工作流 ID（可选，默认使用配置中的值）
            status_callback: 状态回调函数，接收 (status, message) 参数
            
        Returns:
            tuple[bool, str]: (是否成功, 错误消息或空字符串)
        """
        try:
            # 上传图片
            if status_callback:
                status_callback('uploading', '开始上传图片...')
            upload_res = self.upload(img_path=img_path)

            # 兼容 dict/对象两种 data 结构
            upload_file_name = self._get_field(upload_res.data, 'fileName')
            if not upload_file_name:
                # 有些返回可能嵌套，比如 {"uploadInfo": {"fileName": "..."}}
                upload_file_name = self._get_field(
                    self._get_field(upload_res.data, 'uploadInfo', {}),
                    'fileName'
                )

            if not upload_file_name:
                error_msg = f"上传返回缺少 fileName 字段，原始返回：{upload_res.data}"
                logger.error(error_msg)
                return False, error_msg

            # 使用配置的工作流 ID 或传入的
            if not workflow_id:
                workflow_id = settings.AI_API_CONFIG.get(
                    'runninghub_workflow_extract',
                    '1982145274728587266'  # 快速提取模型_V3
                )

            # 默认提示词
            if not prompt:
                prompt = (
                    '提取图片上的花纹，自动补全空白，使得所有位置饱满并且完美衔接，'
                    '去除所有的皱纹和扭曲和凸凹不平，图案自动摆正对齐并且铺平，'
                    '使直线变得笔直，平行的花纹更有规律，没有残缺的花纹和折痕和断痕，'
                    '铺满画布，完整的图案。底色不变的纯色背景，色彩纠正，色彩艳丽，'
                    '色彩要和原图的一模一样，每一处细节色彩颜色要求一模一样，'
                    '不要有雪花点，杂点，噪点。'
                )

            # 创建任务
            if status_callback:
                status_callback('creating', '正在创建任务...')
            node_info_list = [
                {
                    'nodeId': '78',
                    'fieldName': 'image',
                    'fieldValue': upload_file_name,
                },
                {
                    'nodeId': '103',
                    'fieldName': 'text',
                    'fieldValue': prompt,
                },
            ]

            create_res = self.create(workflow_id=workflow_id, node_info_list=node_info_list)

            # 兼容 dict/对象两种 data 结构
            task_id = self._get_field(create_res.data, 'taskId')
            if not task_id:
                task_id = self._get_field(
                    self._get_field(create_res.data, 'createInfo', {}),
                    'taskId'
                )
            if not task_id:
                error_msg = f"创建任务返回缺少 taskId 字段，原始返回：{create_res.data}"
                logger.error(error_msg)
                return False, error_msg

            # 轮询任务状态
            printed_processing = False
            while True:
                status_res = self.status(task_id=task_id)
                if status_res.code == 0:
                    status_data = status_res.data
                    if status_data == 'QUEUED':
                        if status_callback:
                            status_callback('queued', '队列排队中...')
                    elif status_data == 'RUNNING':
                        if not printed_processing:
                            if status_callback:
                                status_callback('processing', '正在处理，请稍等...')
                            printed_processing = True
                    elif status_data == 'FAILED':
                        error_msg = '处理失败'
                        logger.error(f"任务 {task_id} 处理失败")
                        if status_callback:
                            status_callback('failed', error_msg)
                        return False, error_msg
                    elif status_data == 'SUCCESS':
                        if status_callback:
                            status_callback('downloading', '处理成功，正在下载图像...')
                        outputs_res = self.outputs(task_id=task_id)

                        # 兼容 fileUrl 等多种键名
                        img_url = self._extract_first_image_url(outputs_res.data)

                        if not img_url:
                            # 打印可见的键，辅助排查
                            if isinstance(outputs_res.data, list) and outputs_res.data and isinstance(
                                outputs_res.data[0], dict
                            ):
                                keys_preview = list(outputs_res.data[0].keys())
                            elif isinstance(outputs_res.data, dict):
                                keys_preview = list(outputs_res.data.keys())
                            else:
                                keys_preview = type(outputs_res.data).__name__
                            error_msg = (
                                f'未找到返回图片 URL，可用键：{keys_preview}，'
                                f'原始返回：{outputs_res}'
                            )
                            logger.error(error_msg)
                            if status_callback:
                                status_callback('failed', error_msg)
                            return False, error_msg

                        # 下载图片
                        try:
                            # ✅ 下载加长读超时，并捕获超时/请求异常给出清晰日志
                            r = self.session.get(
                                url=img_url,
                                timeout=(10, 180),
                                proxies={'http': None, 'https': None}
                            )
                            r.raise_for_status()
                            
                            # 确保保存目录存在
                            os.makedirs(os.path.dirname(save_path), exist_ok=True)
                            
                            with open(save_path, 'wb') as f:
                                f.write(r.content)
                            logger.info(f'保存成功: {save_path}')
                            if status_callback:
                                status_callback('completed', '处理完成')
                            return True, ''
                        except requests.exceptions.Timeout:
                            error_msg = f'下载超时（>180s）：{img_url}'
                            logger.error(error_msg)
                            if status_callback:
                                status_callback('failed', error_msg)
                            return False, error_msg
                        except requests.RequestException as e:
                            error_msg = f'下载失败：{e}'
                            logger.error(error_msg)
                            if status_callback:
                                status_callback('failed', error_msg)
                            return False, error_msg
                else:
                    error_msg = f'处理失败，信息：{status_res}'
                    logger.error(error_msg)
                    if status_callback:
                        status_callback('failed', error_msg)
                    return False, error_msg

                time.sleep(10)  # 每10秒检查一次

        except Exception as e:
            error_msg = f'工作流调用失败: {str(e)}'
            logger.error(error_msg, exc_info=True)
            if status_callback:
                status_callback('failed', error_msg)
            return False, error_msg

    def seamless_pattern_workflow(
        self,
        *,
        img_path: str,
        save_path: str,
        prompt: str = '',
        workflow_id: Optional[str] = None,
        status_callback: Optional[Callable[[str, str], None]] = None,
    ) -> Tuple[bool, str]:
        """
        适配 RunningHub 四方连续工作流
        """
        try:
            if status_callback:
                status_callback('uploading', '开始上传图片...')
            upload_res = self.upload(img_path=img_path)
            file_name = self._get_field(upload_res.data, "fileName")
            if not file_name:
                file_name = self._get_field(
                    self._get_field(upload_res.data, "uploadInfo", {}),
                    "fileName"
                )
            if not file_name:
                error_msg = f"上传成功但缺少 fileName 字段：{upload_res}"
                logger.error(error_msg)
                return False, error_msg

            if not workflow_id:
                workflow_id = settings.AI_API_CONFIG.get(
                    'runninghub_workflow_seamless',
                    '1982673750778880002'
                )

            if not prompt:
                prompt = (
                    'seamless repeating pattern, perfectly tileable, extract and complete motifs, '
                    'remove wrinkles/folds/distortion, straighten lines and align layout, '
                    'no missing or broken parts, fill the canvas fully, solid background unchanged, '
                    'high contrast, vivid colors, strict color consistency, clean without noise or speckles.'
                )

            node_info_list = [
                {'nodeId': '40', 'fieldName': 'upload', 'fieldValue': file_name},
                {'nodeId': '40', 'fieldName': 'image', 'fieldValue': file_name},
                {'nodeId': '42', 'fieldName': 'string_a', 'fieldValue': prompt},
            ]

            if status_callback:
                status_callback('creating', '正在创建任务...')
            create_res = self.create(workflow_id=workflow_id, node_info_list=node_info_list)
            task_id = self._get_field(create_res.data, "taskId")
            if not task_id:
                task_id = self._get_field(
                    self._get_field(create_res.data, "createInfo", {}),
                    "taskId"
                )
            if not task_id:
                error_msg = f"创建任务失败/无 taskId：{create_res}"
                logger.error(error_msg)
                return False, error_msg

            prompt_tips = self._get_field(create_res.data, "promptTips")
            poll_interval_sec = 10
            max_wait_sec = 15 * 60
            start_ts = time.time()
            last_state = None

            while True:
                status_res = self.status(task_id=task_id)
                if status_res.code != 0:
                    error_msg = f'请求失败：code={status_res.code} msg={status_res.msg} data={status_res.data}'
                    logger.error(error_msg)
                    if status_callback:
                        status_callback('failed', error_msg)
                    return False, error_msg

                state, errs = self._parse_task_state(status_res)

                if state != last_state:
                    if status_callback:
                        status_callback('status', f'当前状态：{state}')
                    last_state = state

                if state in ('QUEUED', 'PENDING', 'RUNNING'):
                    pass
                elif state in ('FAILED', 'CANCELED'):
                    detail = {
                        "statusState": state,
                        "errorMessages": errs,
                        "promptTips": prompt_tips,
                    }
                    try:
                        outputs_res = self.outputs(task_id=task_id)
                        detail["outputs"] = outputs_res.model_dump()
                    except Exception as e:
                        detail["outputsFetchError"] = str(e)
                    error_msg = f"远端任务失败：{detail}"
                    logger.error(error_msg)
                    if status_callback:
                        status_callback('failed', error_msg)
                    return False, error_msg
                elif state == 'SUCCESS':
                    if status_callback:
                        status_callback('downloading', '任务成功，正在拉取输出...')
                    outputs_res = self.outputs(task_id=task_id)
                    if outputs_res.code != 0:
                        error_msg = f"获取输出失败：code={outputs_res.code} msg={outputs_res.msg}"
                        logger.error(error_msg)
                        if status_callback:
                            status_callback('failed', error_msg)
                        return False, error_msg

                    file_url = self._extract_first_image_url(outputs_res.data)
                    if not file_url:
                        if isinstance(outputs_res.data, list) and outputs_res.data and isinstance(outputs_res.data[0], dict):
                            keys_preview = list(outputs_res.data[0].keys())
                        elif isinstance(outputs_res.data, dict):
                            keys_preview = list(outputs_res.data.keys())
                        else:
                            keys_preview = type(outputs_res.data).__name__
                        error_msg = (
                            f"任务成功但未找到输出文件 URL，可用键：{keys_preview}，outputs={outputs_res.data}"
                        )
                        logger.error(error_msg)
                        if status_callback:
                            status_callback('failed', error_msg)
                        return False, error_msg

                    try:
                        r = self.session.get(
                            url=file_url,
                            timeout=(10, 180),
                            proxies={'http': None, 'https': None}
                        )
                        r.raise_for_status()
                        os.makedirs(os.path.dirname(save_path) or ".", exist_ok=True)
                        with open(save_path, 'wb') as f:
                            f.write(r.content)
                        logger.info(f'[seamless] 保存成功: {save_path}')
                        if status_callback:
                            status_callback('completed', 'AI接回位处理完成')
                        return True, ''
                    except requests.exceptions.Timeout:
                        error_msg = f'下载超时（>180s）：{file_url}'
                        logger.error(error_msg)
                        if status_callback:
                            status_callback('failed', error_msg)
                        return False, error_msg
                    except requests.RequestException as e:
                        error_msg = f'下载失败：{e}'
                        logger.error(error_msg)
                        if status_callback:
                            status_callback('failed', error_msg)
                        return False, error_msg
                else:
                    logger.warning(f'[seamless] 未知状态：{state}')

                if time.time() - start_ts > max_wait_sec:
                    error_msg = f"轮询超时（>{max_wait_sec}s），最后状态：{state}"
                    logger.error(error_msg)
                    if status_callback:
                        status_callback('failed', error_msg)
                    return False, error_msg

                time.sleep(poll_interval_sec)

        except Exception as e:
            error_msg = f"四方连续工作流失败: {str(e)}"
            logger.error(error_msg, exc_info=True)
            if status_callback:
                status_callback('failed', error_msg)
            return False, error_msg

