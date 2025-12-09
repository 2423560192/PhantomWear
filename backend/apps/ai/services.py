"""
AI服务调用
"""
import requests
import os
import uuid
import base64
import re
import mimetypes
from typing import Tuple, List

from PIL import Image
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter
from django.conf import settings
from apps.scores.models import ScoreManager
from utils.helpers import sanitize_for_path
from pathlib import Path
import shutil
from datetime import datetime
import logging
import time
from apps.ai.clients.vectorizer_client import VectorizerClient, VectorizerError
from .logging_utils import log_info, log_warning, log_error

logger = logging.getLogger(__name__)


def _generate_uuid_filename(original_filename: str, username: str = None, prefix: str = None) -> str:
    """
    生成使用 UUID 的文件名，避免文件名中的特殊字符导致的编码问题
    
    Args:
        original_filename: 原始文件名（用于获取扩展名）
        username: 用户名（可选）
        prefix: 文件名前缀（可选）
    
    Returns:
        新的文件名，格式为：prefix_username_uuid.ext（如果提供了prefix和username）
        或：uuid.ext（如果没有提供prefix和username）
    """
    # 获取文件扩展名
    ext = Path(original_filename).suffix.lower() if original_filename else '.png'
    if not ext:
        ext = '.png'

    # 生成 UUID（去掉连字符）
    file_uuid = str(uuid.uuid4()).replace('-', '')

    # 构建文件名
    parts = []
    if prefix:
        parts.append(prefix)
    if username:
        safe_username = sanitize_for_path(username)
        parts.append(safe_username)
    parts.append(file_uuid)

    filename = '_'.join(parts) + ext
    return filename


def _convert_path_to_url(file_path):
    """
    将本地文件路径转换为可访问的URL
    """
    if not file_path:
        return None

    file_path_str = str(file_path)

    if file_path_str.startswith('http://') or file_path_str.startswith('https://'):
        return file_path_str

    media_root = getattr(settings, 'MEDIA_ROOT', '')
    if media_root:
        media_root_str = str(media_root)
        if file_path_str.startswith(media_root_str):
            relative_path = os.path.relpath(file_path_str, media_root_str)
            media_url = getattr(settings, 'MEDIA_URL', '/media/')
            return f"{media_url}{relative_path.replace(os.sep, '/')}"

    file_paths = settings.FILE_PATHS
    for key, base_path in file_paths.items():
        base_path_str = str(base_path)
        if file_path_str.startswith(base_path_str):
            relative_path = os.path.relpath(file_path_str, base_path_str)
            return f"/api/ai/files/{key}/{relative_path.replace(os.sep, '/')}"

    return file_path_str


def build_proxy_aware_session(
        verify=None,
        ca_bundle=None,
        total_retries=3,
        backoff_factor=0.5,
        timeout_seconds=None,
):
    """
    构建支持代理的会话
    - 自动读取系统/环境代理: HTTP_PROXY / HTTPS_PROXY / ALL_PROXY / NO_PROXY
    - 证书校验可控: ZFY_SSL_VERIFY=0 可临时关闭；REQUESTS_CA_BUNDLE 指定自签CA
    - 内置重试/超时（如果timeout_seconds为None，则不设置超时）
    """
    ses = requests.Session()

    # 证书校验策略
    if verify is None:
        v_env = os.getenv("ZFY_SSL_VERIFY", "").strip()
        verify = False if v_env == "0" else True
    ses.verify = verify

    ca_env = (ca_bundle or os.getenv("REQUESTS_CA_BUNDLE", "").strip())
    if ca_env:
        ses.verify = ca_env  # 指向自定义 CA bundle 路径

    retry = Retry(
        total=total_retries,
        connect=total_retries,
        read=total_retries,
        status=total_retries,
        backoff_factor=backoff_factor,
        status_forcelist=(500, 502, 503, 504),
        allowed_methods=frozenset(["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]),
    )
    adapter = HTTPAdapter(max_retries=retry, pool_connections=10, pool_maxsize=10)
    ses.mount("http://", adapter)
    ses.mount("https://", adapter)

    # 只有当timeout_seconds不为None时才设置超时
    if timeout_seconds is not None:
        def _wrap_with_timeout(request_func, timeout_seconds):
            def _wrapped(method, url, **kwargs):
                kwargs.setdefault("timeout", timeout_seconds)
                return request_func(method, url, **kwargs)

            return _wrapped

        ses.request = _wrap_with_timeout(ses.request, timeout_seconds)

    return ses


class GeminiNativeImageGenerator:
    """Gemini 原生格式图像生成器 - 支持分辨率指定"""

    def __init__(self, api_key: str,
                 api_url: str = "https://进阶版提取/models/gemini-3-pro-image-preview:generateContent"):
        self.api_key = api_key
        self.api_url = api_url
        self.headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
        # 禁用代理：直接连接API，不使用VPN/系统代理
        self.session = requests.Session()
        self.session.trust_env = False  # 不读取环境变量中的代理设置
        self.session.proxies = {}  # 明确设置为空代理
        # 设置重试策略
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def generate_image_with_resolution(self, prompt: str, output_dir: str,
                                       image_path: str = None, username: str = None,
                                       aspect_ratio: str = "1:1", resolution: str = "2K",
                                       count: int = 1, prompts: List[str] = None) -> Tuple[bool, List[str], str]:
        """
        使用Gemini原生格式生成图像，支持分辨率指定
        
        Args:
            prompt: 提示词
            output_dir: 输出目录
            image_path: 输入图片路径（用于图生图）
            username: 用户名
            aspect_ratio: 宽高比 (1:1, 16:9, 9:16, 4:3, 3:4, 3:2, 2:3, 21:9, 5:4, 4:5)
            resolution: 分辨率 (1K, 2K, 4K)
            count: 生成数量
            
        Returns:
            (成功标志, 保存的文件路径列表, 消息)
        """
        import logging
        logger = logging.getLogger(__name__)

        # 根据分辨率设置超时时间
        timeout_map = {
            "1K": 180,  # 3分钟
            "2K": 300,  # 5分钟
            "4K": 360,  # 6分钟
        }
        timeout = timeout_map.get(resolution, 300)  # 默认5分钟

        try:
            # 准备提示词列表（提示词和图片将在循环中为每张图片单独添加）
            if prompts and len(prompts) == count:
                prompt_list = prompts
                logger.info(
                    f"Gemini原生API请求 - 使用 {count} 个不同提示词, 宽高比: {aspect_ratio}, 分辨率: {resolution}")
            else:
                prompt_list = [prompt] * count
                logger.info(
                    f"Gemini原生API请求 - 提示词: {prompt[:100]}..., 宽高比: {aspect_ratio}, 分辨率: {resolution}")

            # 生成多张图片
            saved_paths = []
            for i in range(count):
                current_prompt = prompt_list[i] if i < len(prompt_list) else prompt_list[0]
                logger.info(f"生成第 {i + 1}/{count} 张图片，使用提示词: {current_prompt[:100]}...")

                # 构建 parts 列表：按照 API 示例顺序先文字后图片，双写蛇形/驼峰字段
                parts = [{"text": current_prompt}]

                # 如果有输入图片，追加图片数据（图生图模式）
                if image_path and os.path.exists(image_path):
                    try:
                        with open(image_path, 'rb') as f:
                            image_data = f.read()
                        image_base64 = base64.b64encode(image_data).decode('utf-8')

                        # 检测图片类型
                        mime_type, _ = mimetypes.guess_type(image_path)
                        if not mime_type or not mime_type.startswith('image/'):
                            # 根据文件扩展名判断
                            if image_path.lower().endswith('.png'):
                                mime_type = 'image/png'
                            elif image_path.lower().endswith(('.jpg', '.jpeg')):
                                mime_type = 'image/jpeg'
                            elif image_path.lower().endswith('.webp'):
                                mime_type = 'image/webp'
                            else:
                                mime_type = 'image/png'  # 默认

                        parts.append({
                            "inline_data": {
                                "mime_type": mime_type,
                                "data": image_base64
                            }
                        })
                    except Exception as e:
                        logger.error(f"读取输入图片失败: {str(e)}")
                        return False, [], f"读取输入图片失败: {str(e)}"

                # 为每张图片创建独立的payload
                current_payload = {
                    "contents": [{
                        "parts": parts
                    }],
                    "generationConfig": {
                        "responseModalities": ["IMAGE"],
                        "imageConfig": {
                            "aspectRatio": aspect_ratio,
                            'image_size': resolution
                        }
                    }
                }

                try:
                    # 发送请求
                    logger.info(f"进阶版Pro URL: {self.api_url}")
                    logger.info(f"预计超时时间: {timeout // 60} 分钟")
                    response = self.session.post(
                        self.api_url,
                        headers=self.headers,
                        json=current_payload,
                        timeout=timeout
                    )

                    if response.status_code != 200:
                        error_msg = f"API请求失败，状态码: {response.status_code}"
                        if response.text:
                            error_msg += f", 响应: {response.text[:200]}"
                        logger.error(error_msg)
                        return False, [], error_msg

                    # 解析响应
                    result = response.json()

                    # 记录完整的 API 响应（用于调试，特别是在错误情况下）
                    import json
                    full_resp = json.dumps(result, ensure_ascii=False)
                    # 提取图片数据（兼容 candidates 为 None 或非列表的情况）
                    candidates = result.get("candidates")
                    if not candidates or not isinstance(candidates, list):
                        logger.error(f"未找到 candidates，完整响应: {full_resp[:2000]}")
                        return False, [], "未找到图片数据"

                    candidate = candidates[0]

                    if "content" not in candidate or "parts" not in candidate["content"]:
                        logger.error(
                            f"响应格式错误，完整响应: {full_resp[:2000]}, 候选项: {json.dumps(candidate, ensure_ascii=False, indent=2)}")
                        return False, [], "响应格式错误"

                    parts = candidate["content"]["parts"]
                    # 检查 parts 是否为 None 或非列表
                    if parts is None or not isinstance(parts, list):
                        logger.error(
                            f"parts 为空或格式错误，完整响应: {full_resp[:2000]}, 候选项: {json.dumps(candidate, ensure_ascii=False, indent=2)}")
                        return False, [], "响应格式错误：parts 为空或格式错误"

                    output_image_data = None

                    for part in parts:
                        # 尝试驼峰命名
                        if "inlineData" in part and "data" in part["inlineData"]:
                            output_image_data = part["inlineData"]["data"]
                            break
                        # 兼容下划线命名
                        elif "inline_data" in part and "data" in part["inline_data"]:
                            output_image_data = part["inline_data"]["data"]
                            break

                    if not output_image_data:
                        logger.error(f"未找到图片数据，parts: {parts}, 完整响应: {full_resp[:2000]}")
                        return False, [], "未找到图片数据"

                    # 解码并保存图片
                    decoded_data = base64.b64decode(output_image_data)

                    # 生成输出文件名
                    suffix = f"_{i + 1}" if count > 1 else ""
                    filename = _generate_uuid_filename(f"gemini_advanced{suffix}.png", username, "高级提取")
                    output_path = Path(output_dir) / filename

                    # 确保输出目录存在
                    output_path.parent.mkdir(parents=True, exist_ok=True)

                    with open(output_path, 'wb') as f:
                        f.write(decoded_data)

                    saved_paths.append(str(output_path))
                    logger.info(f"图片 {i + 1}/{count} 保存成功: {output_path}")

                except requests.exceptions.Timeout:
                    error_msg = f"请求超时（超过 {timeout} 秒）"
                    logger.error(f"生成第 {i + 1} 张图片失败: {error_msg}")
                    if i == 0:  # 如果第一张就失败，直接返回错误
                        return False, [], error_msg
                    # 如果不是第一张，继续尝试生成剩余的图片
                    continue
                except Exception as e:
                    logger.error(f"生成第 {i + 1} 张图片失败: {str(e)}", exc_info=True)
                    if i == 0:  # 如果第一张就失败，直接返回错误
                        return False, [], f"生成图片失败: {str(e)}"
                    # 如果不是第一张，继续尝试生成剩余的图片
                    continue

            if saved_paths:
                return True, saved_paths, f"成功生成 {len(saved_paths)} 张图片"
            else:
                return False, [], "未能生成任何图片"

        except Exception as e:
            logger.error(f"Gemini原生API调用异常: {str(e)}", exc_info=True)
            return False, [], f"API调用异常: {str(e)}"


class VisionImageGenerator:
    """Vision 图像生成器 - 直接调用 API"""

    def __init__(self, api_key: str, api_url: str):
        self.api_key = api_key
        self.api_url = api_url
        self.headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
        # 禁用代理：直接连接API，不使用VPN/系统代理
        # 创建一个普通的session，明确禁用代理
        self.session = requests.Session()
        self.session.trust_env = False  # 不读取环境变量中的代理设置
        self.session.proxies = {}  # 明确设置为空代理
        # 设置重试策略
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def generate_image(self, prompt: str, model: str, output_dir: str,
                       image_path: str = None, username: str = None) -> Tuple[bool, List[str], str]:
        """
        生成图像（支持进阶版提取模型）
        返回: (成功标志, 保存的文件路径列表, 消息)
        """
        import logging
        logger = logging.getLogger(__name__)

        # 处理提示词：根据进阶版提取文档要求
        processed_prompt = prompt.strip()

        # 确保包含明确的生成图片指令（根据文档建议）
        if "Generate an image" not in processed_prompt and "generate an image" not in processed_prompt.lower():
            processed_prompt = f"Generate an image: {processed_prompt}"

        # 确保包含 base64 输出指令
        if "base64" not in processed_prompt.lower() and "Output the result as base64" not in processed_prompt:
            processed_prompt = f"{processed_prompt} Output the result as base64 encoded image."

        log_info(logger, '进阶版提取', 'Prompt', '生成最终提示词', preview=processed_prompt[:120])

        # 关键：把文本和可选图片一起放进 content
        contents = [{"type": "text", "text": processed_prompt}]
        if image_path and os.path.exists(image_path):
            mime = mimetypes.guess_type(image_path)[0] or "image/png"
            with open(image_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            contents.append({
                "type": "image_url",
                "image_url": {"url": f"data:{mime};base64,{b64}"}
            })

        payload = {
            "model": model,
            "stream": False,
            "messages": [{"role": "user", "content": contents}]
        }

        try:
            # 使用 session.post（走代理/重试/证书策略）
            # AI相关功能不设置超时，允许长时间等待
            log_info(
                logger,
                '进阶版提取',
                'Request',
                '调用API',
                url=self.api_url,
                model=model,
                prompt_preview=processed_prompt[:100]
            )

            r = self.session.post(self.api_url, headers=self.headers, json=payload)

            # 记录响应状态
            log_info(logger, '进阶版提取', 'Response', '收到HTTP状态', status=r.status_code)

            # 检查HTTP错误
            if r.status_code >= 500:
                error_msg = f"服务器错误 {r.status_code}: {r.text[:200]}"
                log_error(logger, '进阶版提取', 'Response', error_msg)
                return False, [], error_msg

            r.raise_for_status()
            result = r.json()

            # 检查响应格式
            if "choices" not in result or not result["choices"]:
                log_error(logger, '进阶版提取', 'Response', 'API返回格式错误', raw=result)
                return False, [], f"API返回格式错误，可能是内容被限制"

            content = result["choices"][0]["message"]["content"]

            # 检查是否为空响应（文档提到的空返回问题）
            if not content or len(content.strip()) < 50:
                log_warning(logger, '进阶版提取', 'Response', '响应内容过短或为空', preview=content)
                return False, [], "API返回空响应，可能内容触发了限制（版权/NSFW）"

            # 检查输出token数（根据文档，token太少说明只输出了文字没有图片）
            usage = result.get("usage", {})
            completion_tokens = usage.get("completion_tokens", 0)
            log_info(logger, '进阶版提取', 'Response', '输出tokens', completion_tokens=completion_tokens)

            if completion_tokens < 100:
                log_warning(logger, '进阶版提取', 'Response', '输出tokens过少，可能只有文字',
                            completion_tokens=completion_tokens)

            log_info(logger, '进阶版提取', 'Response', '响应长度', length=len(content))

        except Exception as e:
            extra = {}
            if hasattr(e, 'response') and hasattr(e.response, 'text'):
                extra['response_preview'] = e.response.text[:500]
            log_error(
                logger,
                '进阶版提取',
                'Request',
                f'API调用失败: {str(e)}',
                url=self.api_url,
                model=model,
                **extra
            )
            return False, [], f"API调用失败: {str(e)}"

        # 自定义文件命名规则（使用UUID，避免中文/特殊字符导致的路径问题）
        saved_files = []
        counter = 1
        output_dir_path = Path(output_dir)
        output_dir_path.mkdir(parents=True, exist_ok=True)

        # 提取Base64格式图片（主模型输出）
        log_info(logger, '进阶版提取', 'Base64', '开始提取Base64图片')
        b64s = re.findall(r"data:image/(?:png|jpeg|jpg|webp);base64,([A-Za-z0-9+/=]+)", content)
        log_info(logger, '进阶版提取', 'Base64', '提取结果', count=len(b64s))

        for b in b64s[:3]:
            try:
                data = base64.b64decode(b)
                if len(data) < 100:  # 跳过太小的数据
                    continue
                ext = "png" if data[:8] == b"\x89PNG\r\n\x1a\n" else "jpg"
                filename = _generate_uuid_filename(f"swiftai_{counter}.{ext}", username, "premium")
                save_path = output_dir_path / filename
                with open(save_path, "wb") as f:
                    f.write(data)
                saved_files.append(str(save_path))
                log_info(
                    logger,
                    '进阶版提取',
                    'Base64',
                    '保存成功',
                    filename=filename,
                    size=len(data)
                )
                counter += 1
            except Exception as e:
                log_error(logger, '进阶版提取', 'Base64', '解码失败', error=str(e))

        # 提取URL格式图片（OSS模型输出）
        log_info(logger, '进阶版提取', 'URL', '开始提取URL图片')
        urls = []
        # 支持多种URL格式（根据文档）
        url_patterns = [
            r"!\[.*?\]\((https?://[^\)]+\.(?:png|jpg|jpeg|gif|webp)(?:\?[^\)]*)?)\)",  # Markdown格式
            r"(https?://[^\s\"'<>]+\.(?:png|jpg|jpeg|gif|webp)(?:\?[^\s\"'<>]*)?)",  # 标准URL
        ]
        for pat in url_patterns:
            urls += re.findall(pat, content, re.IGNORECASE)

        # 去重
        urls = list(dict.fromkeys(urls))
        log_info(logger, '进阶版提取', 'URL', '提取结果', count=len(urls))

        for url in urls[:3]:
            try:
                log_info(logger, '进阶版提取', 'URL', '下载远程图片', url_preview=url[:80])
                # 使用 session.get（走代理/重试/证书策略，不设置超时）
                resp = self.session.get(url, verify=False)  # 跳过SSL验证
                resp.raise_for_status()
                data = resp.content

                if len(data) < 100:  # 跳过太小的数据
                    log_warning(logger, '进阶版提取', 'URL', '图片过小已跳过')
                    continue

                # 检测图片格式
                ext = "png" if data[:8] == b"\x89PNG\r\n\x1a\n" else ("jpg" if data[:3] == b"\xff\xd8\xff" else "webp")
                filename = _generate_uuid_filename(f"swiftai_{counter}.{ext}", username, "premium")
                save_path = output_dir_path / filename
                with open(save_path, "wb") as f:
                    f.write(data)
                saved_files.append(str(save_path))
                log_info(
                    logger,
                    '进阶版提取',
                    'URL',
                    '保存成功',
                    filename=filename,
                    size=len(data)
                )
                counter += 1
            except Exception as e:
                log_error(logger, '进阶版提取', 'URL', '图片下载失败', error=str(e))

        if saved_files:
            log_info(logger, '进阶版提取', 'Result', '图片保存完成', count=len(saved_files))
            return True, saved_files, f"成功保存 {len(saved_files)} 张图片"

        # 如果没有图片，显示部分响应内容帮助调试
        log_error(logger, '进阶版提取', 'Result', '未检测到有效图片数据', preview=content[:500])
        return False, [], f"未检测到有效图片数据，API可能只返回了文字。响应预览: {content[:200]}"


# 已弃用：此函数未被使用，所有AI服务现在都直接实现
# def call_ai_service(service_name, endpoint, data, timeout=None):
#     """
#     调用AI服务
#     注意：此函数已弃用，当前未在代码中使用
#     """
#     pass


def call_extract_basic_service(image_path, username, prompt, count=1, task_no=1):
    """
    普通版AI提取服务 - 直接集成到Django（使用 Sora Image API）
    """

    # 禁用代理（避免代理连接问题）
    # 如果需要使用代理，可以在运行前设置环境变量：HTTP_PROXY, HTTPS_PROXY
    os.environ.setdefault('NO_PROXY', '*')

    # 配置（基础提取使用 AI_SERVICE_BASIC_SECRET）
    api_key = settings.AI_API_CONFIG.get('basic_api_key')
    api_url = settings.AI_API_CONFIG.get('basic_api_url', 'https://api.apiyi.com/v1/chat/completions')
    model = settings.AI_API_CONFIG.get('basic_model', 'gpt-4o-image')  # 使用 Sora Image 模型

    if not api_key:
        return False, {
            'success': False,
            'message': '未配置 API_KEY，请在环境变量中设置 AI_SERVICE_BASIC_SECRET'
        }

    # 验证生成数量
    if count not in [1, 2]:
        return False, {
            'success': False,
            'message': '生成数量只能是1或2'
        }

    # 设置输出目录
    safe_username = sanitize_for_path(username)
    output_dir = Path(settings.FILE_PATHS['extract']) / safe_username
    output_dir.mkdir(parents=True, exist_ok=True)

    logs = []
    output_paths = []

    # 使用代理友好的会话（AI相关功能不设置超时，允许长时间等待）
    session = build_proxy_aware_session(timeout_seconds=None, total_retries=5)

    # 生成多张图片
    logs.append(f"开始生成 {count} 张图片...")

    # 构建提示词
    full_prompt = prompt or '这是一个印花图案，请帮我提取印花图案并输出，白色背景，高清，简洁'

    # 构建消息内容
    messages_content = []
    image_added = False

    # 如果有参考图片（使用参考图）
    if image_path and os.path.exists(image_path):
        try:
            mime_type, _ = mimetypes.guess_type(image_path)
            if not mime_type or not mime_type.startswith('image/'):
                mime_type = 'image/png'

            with open(image_path, 'rb') as f:
                image_data = f.read()
                base64_str = base64.b64encode(image_data).decode('utf-8')

            messages_content = [
                {
                    "type": "text",
                    "text": full_prompt
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{mime_type};base64,{base64_str}"
                    }
                }
            ]
            image_added = True
        except Exception as e:
            logger.warning(f"图片输入格式不支持，将仅使用文本: {e}")
            image_added = False

    # 如果不支持图片输入或添加失败，仅使用文本
    if not image_added:
        messages_content = full_prompt

    messages = [{"role": "user", "content": messages_content}]

    # 准备请求头
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    try:
        # 循环调用 API，每次生成一张图片
        logger.info(f"开始循环调用API，生成 {count} 张图片...")
        for i in range(count):
            image_num = i + 1
            logger.info(f"第 {image_num}/{count} 次调用API...")
            logs.append(f"开始生成第 {image_num} 张图片...")

            # 每次请求都使用 n=1，确保只生成一张图片
            payload = {
                "model": model,
                "messages": messages,  # 每次都使用同一个参考图
                "n": 1  # 每次只生成一张
            }

            # 调用 API（AI相关功能不设置超时，允许长时间等待）
            response = session.post(api_url, headers=headers, json=payload)
            response.raise_for_status()
            api_result = response.json()

            # 记录完整的 API 响应（调试用）
            logger.info(f"第 {image_num} 次API调用响应：{api_result}")
            logger.info(f"第 {image_num} 次API响应结构: choices数量={len(api_result.get('choices', []))}")
            if logger.isEnabledFor(logging.DEBUG):
                import json
                logger.debug(f"第 {image_num} 次API完整响应: {json.dumps(api_result, ensure_ascii=False, indent=2)}")

            # 获取 choices（应该只有一个，因为 n=1）
            choices = api_result.get('choices', [])
            if not choices:
                error_msg = f"第 {image_num} 次API调用返回中没有找到 choices"
                logger.error(error_msg)
                logs.append(error_msg)
                continue

            # 处理第一个（也是唯一的）choice
            choice = choices[0]
            try:
                # 提取图片 URL（Markdown 格式: ![alt](url)）
                content = choice.get('message', {}).get('content', '')
                logger.info(f"第 {image_num} 张图片的 content 长度: {len(content)} 字符")

                # 查找 Markdown 格式的图片链接
                image_urls = re.findall(r'!\[.*?\]\((https?://[^)]+)\)', content)
                logger.info(f"第 {image_num} 张图片找到 Markdown 格式图片URL数量: {len(image_urls)}")

                # 如果没找到，尝试直接查找 URL
                if not image_urls:
                    image_urls = re.findall(r'(https?://[^\s"\'<>]+\.(?:png|jpg|jpeg|webp))', content, re.IGNORECASE)
                    logger.info(f"第 {image_num} 张图片找到直接格式图片URL数量: {len(image_urls)}")

                if not image_urls:
                    logger.warning(f"第 {image_num} 张图片中未找到图片URL，content前100字符: {content[:100]}")
                    logs.append(f"第 {image_num} 张图片生成失败: 未在响应中找到图片URL")
                    continue

                # 取第一个图片 URL
                image_url = image_urls[0]
                logger.info(f"第 {image_num} 张图片URL: {image_url}")
                logs.append(f"第 {image_num} 张图片生成成功，开始下载...")

                # 构建保存路径（使用UUID格式避免中文和特殊字符问题）
                if count == 1:
                    filename = _generate_uuid_filename('普通版.png', username, 'extract_basic')
                else:
                    filename = _generate_uuid_filename(f'普通版_{image_num}.png', username, 'extract_basic')
                save_path = output_dir / filename

                # 下载图片
                try:
                    download_response = session.get(image_url)
                    download_response.raise_for_status()

                    # 确保目录存在
                    save_path.parent.mkdir(parents=True, exist_ok=True)

                    # 保存文件
                    with open(save_path, 'wb') as f:
                        f.write(download_response.content)

                    output_paths.append(str(save_path))
                    logs.append(f"第 {image_num} 张图片保存成功: {save_path.name}")
                    logger.info(f"第 {image_num} 张图片已添加到输出列表，当前总数: {len(output_paths)}")
                except Exception as e:
                    logger.error(f"第 {image_num} 张图片下载失败: {str(e)}")
                    logs.append(f"第 {image_num} 张图片下载失败: {str(e)}")

            except Exception as e:
                logger.error(f"第 {image_num} 张图片处理失败: {str(e)}", exc_info=True)
                logs.append(f"第 {image_num} 张图片处理失败: {str(e)}")

        # 记录最终结果
        logger.info(f"所有API调用完成，成功保存 {len(output_paths)} 张图片，期望数量: {count}")
        logs.append(f"处理完成: 成功 {len(output_paths)}/{count} 张")

    except requests.exceptions.RequestException as e:
        error_msg = f"API调用失败: {str(e)}"
        logger.error(error_msg)
        logs.append(error_msg)
    except Exception as e:
        error_msg = f"生成图片失败: {str(e)}"
        logger.error(error_msg)
        logs.append(error_msg)

    # 判断结果
    if output_paths:
        result = {
            'success': True,
            'message': f'成功生成 {len(output_paths)} 张图片',
            'logs': logs
        }

        # 兼容单张和多张格式
        if count == 1:
            result['output_path'] = output_paths[0]
        else:
            result['output_path'] = output_paths[0]  # 兼容字段
            result['output_paths'] = output_paths

        # 如果有原图，添加备份路径
        if image_path and os.path.exists(image_path):
            try:
                backup_dir = Path(settings.FILE_PATHS['uploads_extract']) / safe_username
                backup_dir.mkdir(parents=True, exist_ok=True)
                source_path = Path(image_path)
                backup_path = backup_dir / source_path.name
                if source_path.resolve() != backup_path.resolve():
                    shutil.copy(source_path, backup_path)
                result['backup_path'] = str(backup_path)
            except Exception as e:
                logger.warning(f"备份原图失败: {e}")

        return True, result
    else:
        return False, {
            'success': False,
            'message': '所有图片生成失败',
            'logs': logs
        }


# 已弃用：模拟版本，生产代码未使用，如需测试请使用测试脚本
def call_extract_basic_service2(image_path, username, prompt, count=1, task_no=1):
    """
    普通版AI提取服务 - 模拟版本（用于测试）
    【已弃用】此函数未在生产代码中使用，仅供测试参考
    【模拟模式】添加了 time.sleep(20) 用于测试，返回固定值，不实际调用API
    """
    import logging
    import time
    logger = logging.getLogger(__name__)

    # 验证生成数量
    if count not in [1, 2]:
        return False, {
            'success': False,
            'message': '生成数量只能是1或2'
        }
    # 设置输出目录
    safe_username = sanitize_for_path(username)
    output_dir = Path(settings.FILE_PATHS['extract']) / safe_username
    output_dir.mkdir(parents=True, exist_ok=True)

    logs = []
    output_paths = []

    # ===== 模拟处理时间 =====
    logger.info("【模拟模式】开始处理任务，模拟处理时间 20 秒...")
    logs.append("开始上传图片并创建任务")
    logs.append("图片上传完成，正在创建AI任务...")
    time.sleep(10)
    logger.info("【模拟模式】处理完成")
    # ===== 模拟处理时间结束 =====

    # 生成多张图片的模拟路径
    for i in range(count):
        logs.append(f"开始生成第 {i + 1}/{count} 张图片...")

        # 构建保存路径（但不实际创建文件，使用UUID格式避免中文和特殊字符问题）
        if count == 1:
            filename = _generate_uuid_filename('普通版.png', username, 'extract_basic')
        else:
            filename = _generate_uuid_filename(f'普通版_{i + 1}.png', username, 'extract_basic')
        save_path = output_dir / filename

        # 添加到输出路径列表（模拟生成成功）
        output_paths.append(str(save_path))
        logs.append(f"第 {i + 1} 张图片生成成功: {save_path.name}")

    logs.append("所有图片生成完成")

    # 构建返回结果
    result = {
        'success': True,
        'message': f'成功生成 {len(output_paths)} 张图片（模拟模式）',
        'logs': logs
    }

    # 兼容单张和多张格式
    if count == 1:
        result['output_path'] = output_paths[0]
    else:
        result['output_path'] = output_paths[0]  # 兼容字段
        result['output_paths'] = output_paths

    # 如果有原图，添加备份路径（实际备份）
    if image_path and os.path.exists(image_path):
        try:
            backup_dir = Path(settings.FILE_PATHS['uploads_extract']) / safe_username
            backup_dir.mkdir(parents=True, exist_ok=True)
            source_path = Path(image_path)
            backup_path = backup_dir / source_path.name
            if source_path.resolve() != backup_path.resolve():
                shutil.copy(source_path, backup_path)
            result['backup_path'] = str(backup_path)
        except Exception as e:
            logger.warning(f"备份原图失败: {e}")

    return True, result


def call_extract_premium_service(image_path, username, prompt, count=1, task_no=1, prompts=None):
    """

    调用进阶版AI提取服务 - 直接调用 Vision API
    """
    api_config = settings.AI_API_CONFIG
    api_key = api_config.get('premium_api_key')
    api_url = api_config.get('premium_api_url')
    model = api_config.get('premium_model')

    if not api_key:
        return False, {'message': '未配置 API_KEY，请在环境变量中设置 API_KEY 或 AIYI_API_KEY'}

    # 验证生成数量
    if count not in [1, 2, 4]:
        return False, {
            'success': False,
            'message': '生成数量只能是1或2'
        }

    # 设置输出目录
    output_dir = Path(settings.FILE_PATHS['premium']) / sanitize_for_path(username)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 使用传入的提示词（已经在 views.py 中处理了模板）
    # 如果提供了4个提示词，使用它们；否则使用单个提示词
    if prompts and len(prompts) == count:
        merged_prompts = prompts
        logger.info(f"使用 {count} 个不同的提示词生成图片")
    else:
        merged_prompts = [prompt or ''] * count
        if count == 4:
            logger.warning(f"未提供4个提示词，使用单个提示词生成4张图片: {prompt[:50] if prompt else 'None'}...")

    # 初始化生成器
    generator = VisionImageGenerator(api_key, api_url)

    # 批量生成图像（根据进阶版提取文档建议，使用双模型重试机制）
    all_outputs = []
    logs = []

    for i in range(count):
        current_prompt = merged_prompts[i] if i < len(merged_prompts) else merged_prompts[0]
        logs.append(f"开始生成第 {i + 1}/{count} 张图片...")
        logger.info(f"开始生成第 {i + 1}/{count} 张图片，使用提示词：{current_prompt[:100]}...")

        # 首先尝试主模型（Base64输出）
        success, saved_files, message = generator.generate_image(
            prompt=current_prompt,
            model=model,  # gemini-2.5-flash-image
            output_dir=str(output_dir),
            image_path=image_path,
            username=username
        )

        # 如果主模型失败，尝试OSS模型（URL输出）作为备用
        if not success and 'oss' not in model:
            backup_model = model + '-oss'
            logs.append(f"主模型失败，尝试备用模型: {backup_model}")
            logger.warning(f"主模型失败: {message}，尝试备用模型: {backup_model}")

            success, saved_files, message = generator.generate_image(
                prompt=current_prompt,
                model=backup_model,  # gemini-2.5-flash-image-oss
                output_dir=str(output_dir),
                image_path=image_path,
                username=username
            )

        if success:
            # 只取第一张图片（因为每次调用应该只生成1张）
            if saved_files:
                all_outputs.append(saved_files[0])
                if len(saved_files) > 1:
                    logger.warning(f"第 {i + 1} 张图片生成时返回了 {len(saved_files)} 张图片，只使用第一张")
            logs.append(f"第 {i + 1} 张图片生成成功: {message}")
            logger.info(f"第 {i + 1} 张图片生成成功: {message}")
        else:
            logs.append(f"第 {i + 1} 张图片生成失败（含重试）: {message}")
            logger.error(f"第 {i + 1} 张图片生成失败（含重试）: {message}")

    if all_outputs:
        return True, {
            'success': True,
            'output_paths': all_outputs,
            'message': f'成功生成 {len(all_outputs)} 张图片',
            'logs': logs
        }
    else:
        return False, {
            'success': False,
            'message': '所有图片生成失败',
            'logs': logs
        }


def call_extract_enhanced_service(image_path, username, prompt, task_no):
    """
    调用增强版AI提取服务 - 使用 RunningHub 工作流
    """
    from .runninghub_client import RunningHubClient

    # 设置输出目录
    safe_username = sanitize_for_path(username)
    output_dir = Path(settings.FILE_PATHS['enhanced']) / safe_username
    output_dir.mkdir(parents=True, exist_ok=True)

    logger.info(f'增强版提示词：{prompt}')

    # 生成输出文件名（使用UUID格式避免中文和特殊字符问题）
    filename = _generate_uuid_filename('增强版.png', username, 'extract_enhanced')
    output_path = output_dir / filename

    # 状态日志收集
    status_logs = []

    def status_callback(status, message):
        """状态回调函数，收集日志"""
        status_logs.append(message)
        logger.info(f"[增强版提取] {status}: {message}")

    try:
        # 初始化客户端
        client = RunningHubClient()

        # 调用工作流API
        success, error_msg = client.extract_pattern(
            img_path=image_path,
            save_path=str(output_path),
            prompt=prompt or '',
            status_callback=status_callback
        )

        if success and os.path.exists(output_path):
            # 备份原图
            backup_path = None
            try:
                upload_dir = Path(settings.FILE_PATHS['uploads_enhanced']) / safe_username
                upload_dir.mkdir(parents=True, exist_ok=True)
                source_path = Path(image_path)
                backup_path = upload_dir / source_path.name
                if source_path.resolve() != backup_path.resolve():
                    shutil.copy(source_path, backup_path)
            except Exception as e:
                logger.warning(f"备份原图失败: {e}")

            return True, {
                'success': True,
                'output_path': str(output_path),
                'backup_path': str(backup_path) if backup_path and os.path.exists(backup_path) else '',
                'message': '增强版AI提取完成',
                'logs': status_logs if status_logs else ['开始上传图片并创建任务',
                                                         '增强版AI提取处理完成，已返回结果并保存到本地']
            }
        else:
            return False, {
                'success': False,
                'message': error_msg or '处理完成但未找到输出文件',
                'logs': status_logs if status_logs else ['处理失败']
            }
    except ValueError as e:
        # API Key 未配置
        logger.error(f"RunningHub 配置错误: {e}")
        return False, {
            'success': False,
            'message': f'配置错误: {str(e)}',
            'logs': [f'错误: {str(e)}']
        }
    except Exception as e:
        logger.error(f"增强版提取失败: {str(e)}", exc_info=True)
        return False, {
            'success': False,
            'message': f'工作流调用失败: {str(e)}',
            'logs': status_logs if status_logs else [f'错误: {str(e)}']
        }


def call_seamless_service(image_path, username, prompt, task_no):
    """
    调用AI接回位服务 - 使用 RunningHub 工作流
    """
    from .runninghub_client import RunningHubClient

    safe_username = sanitize_for_path(username)
    output_dir = Path(settings.FILE_PATHS['seamless']) / safe_username
    output_dir.mkdir(parents=True, exist_ok=True)

    # 生成输出文件名（使用UUID格式避免中文和特殊字符问题）
    filename = _generate_uuid_filename('接回位.png', username, 'seamless')
    output_path = output_dir / filename

    status_logs = []

    logger.info(f"AI接回位提示词：{prompt}")

    def status_callback(status, message):
        status_logs.append(message)
        logger.info(f"[AI接回位] {status}: {message}")

    try:
        client = RunningHubClient()
        success, error_msg = client.seamless_pattern_workflow(
            img_path=image_path,
            save_path=str(output_path),
            prompt=prompt or '',
            status_callback=status_callback
        )

        if success and os.path.exists(output_path):
            backup_path = None
            try:
                upload_dir = Path(settings.FILE_PATHS['uploads_seamless']) / safe_username
                upload_dir.mkdir(parents=True, exist_ok=True)
                source_path = Path(image_path)
                backup_path = upload_dir / source_path.name
                if source_path.resolve() != backup_path.resolve():
                    shutil.copy(source_path, backup_path)
            except Exception as e:
                logger.warning(f"备份原图失败: {e}")

            return True, {
                'success': True,
                'output_path': str(output_path),
                'backup_path': str(backup_path) if backup_path and os.path.exists(backup_path) else '',
                'message': 'AI接回位处理完成',
                'logs': status_logs if status_logs else ['开始上传图片并创建任务',
                                                         'AI接回位处理完成，已返回结果并保存到本地']
            }
        else:
            return False, {
                'success': False,
                'message': error_msg or '处理完成但未找到输出文件',
                'logs': status_logs if status_logs else ['处理失败']
            }
    except ValueError as e:
        logger.error(f"RunningHub 配置错误: {e}")
        return False, {
            'success': False,
            'message': f'配置错误: {str(e)}',
            'logs': [f'错误: {str(e)}']
        }
    except Exception as e:
        logger.error(f"AI接回位失败: {str(e)}", exc_info=True)
        return False, {
            'success': False,
            'message': f'工作流调用失败: {str(e)}',
            'logs': status_logs if status_logs else [f'错误: {str(e)}']
        }


def _normalize_vector_format(fmt):
    fmt = (fmt or 'eps').lower()
    return fmt if fmt in ('eps', 'svg') else 'eps'


def call_vectorize_service(image_path, username, fmt='eps'):
    """
    调用AI矢量化服务
    """
    logs = []
    source_path = Path(image_path)
    if not source_path.exists():
        return False, {
            'success': False,
            'message': '原始图片不存在或已被删除',
            'logs': ['未找到原始上传文件']
        }

    safe_username = sanitize_for_path(username) or 'unknown'
    fmt = _normalize_vector_format(fmt)

    output_dir = Path(settings.FILE_PATHS['vectorize'])
    output_dir.mkdir(parents=True, exist_ok=True)

    # 使用UUID格式生成文件名，避免中文和特殊字符问题
    filename = _generate_uuid_filename(f'vector.{fmt}', username, 'vectorize')
    output_path = output_dir / filename

    service_cfg = settings.AI_SERVICES.get('vectorize', {})
    base_url = service_cfg.get('url', 'http://127.0.0.1:7090')
    timeout = int(service_cfg.get('timeout', 1000) or 1000)
    poll_interval_env = os.getenv('AI_SERVICE_VECTORIZE_POLL_INTERVAL', '')
    try:
        poll_interval = int(poll_interval_env)
    except (TypeError, ValueError):
        poll_interval = 2

    logger.info('开始调用矢量化服务')
    client = VectorizerClient(base_url=base_url, verify=service_cfg.get('verify'))

    try:
        saved_path = client.image_to_vector(
            str(source_path),
            fmt=fmt,
            save_path=str(output_path),
            timeout=timeout,
            poll_interval=poll_interval,
        )
        logger.info(f"矢量化完成，文件已保存：{Path(saved_path).name}")
        return True, {
            'success': True,
            'output_path': saved_path,
            'backup_path': str(source_path),
            'message': f'AI矢量化完成（{fmt.upper()}）',
            'logs': logs
        }
    except VectorizerError as e:
        logs.append(str(e))
        return False, {
            'success': False,
            'message': str(e),
            'logs': logs
        }
    except Exception as e:
        logger.error(f"AI矢量化失败: {str(e)}", exc_info=True)
        logs.append('AI矢量化过程中发生系统异常')
        return False, {
            'success': False,
            'message': f'AI矢量化失败: {str(e)}',
            'logs': logs
        }


def call_repaint_service(image_path, username, params):
    """
    调用AI重绘服务 - 使用 Ultra 模型
    """
    from .clients.enhance_client import SupirClient, SupirError

    # 获取 Ultra 服务配置
    service_cfg = settings.AI_SERVICES.get('repaint', {})
    base_url = service_cfg.get('url', 'https://a1.zifeiyuai.top:2345')
    timeout = int(service_cfg.get('timeout', 1200) or 1200)  # 默认20分钟，适应高清重绘的较长处理时间

    # 设置输出目录
    safe_username = sanitize_for_path(username)
    output_dir = Path(settings.FILE_PATHS['repaint']) / safe_username
    output_dir.mkdir(parents=True, exist_ok=True)

    logs = []
    output_paths = []

    try:
        # 初始化 Ultra 客户端
        client = SupirClient(base_url=base_url, verify=service_cfg.get('verify'))

        # 从 params 中提取参数（使用默认值）
        username = params.get('username', username)  # 使用传入的 username 或默认值
        prompt = params.get('prompt', '')
        a_prompt = params.get('a_prompt', '')
        n_prompt = params.get('n_prompt', '')
        num_samples = int(params.get('num_samples', 1))
        upscale = int(params.get('upscale', 2))
        edm_steps = int(params.get('edm_steps', 45))
        s_stage1 = float(params.get('s_stage1', -1.0))
        s_stage2 = float(params.get('s_stage2', 1.0))
        s_cfg = float(params.get('s_cfg', 4.0))
        seed = int(params.get('seed', -1))
        random_seed = bool(params.get('random_seed', seed == -1))
        s_churn = int(params.get('s_churn', 5))
        s_noise = float(params.get('s_noise', 1.003))
        color_fix_type = params.get('color_fix_type', 'Wavelet')
        diff_dtype = params.get('diff_dtype', 'fp16')
        ae_dtype = params.get('ae_dtype', 'bf16')
        gamma_correction = float(params.get('gamma', 1.0))
        linear_cfg = bool(params.get('linear_cfg', True))
        linear_s_stage2 = bool(params.get('linear_s_stage2', False))
        spt_linear_cfg = float(params.get('cfg_start', params.get('spt_linear_CFG', 3.0)))
        spt_linear_s_stage2 = float(params.get('stage2_start', params.get('spt_linear_s_stage2', 0.0)))
        model_select = params.get('model_select', 'v0-Q')

        # 新增参数（完整 API）
        # 转换 style 格式：前端可能使用英文值，需要转换为中文
        style_map = {
            'general': '通用风格',
            'clean': '高清通透',
            'portrait': '质感人像',
            'commercial': '商业广告',
        }
        style_raw = params.get('style', '通用风格')
        style = style_map.get(style_raw, style_raw) if isinstance(style_raw, str) else '通用风格'

        # 转换 model_variant 格式：前端可能使用简化值，需要转换为完整模型文件名
        model_map = {
            'ultra_v0q': '1.高清重绘模型还原度增强版_v3.0.safetensors',
            'ultra_v0f': '2.相似度重绘模型_v4.0.safetensors',
        }
        model_variant_raw = params.get('model_variant', params.get('model', '2.相似度重绘模型_v4.0.safetensors'))
        model = model_map.get(model_variant_raw, model_variant_raw) if isinstance(model_variant_raw,
                                                                                  str) else '2.相似度重绘模型_v4.0.safetensors'
        main_prompt = params.get('main_prompt', params.get('job_note', ''))
        qs = params.get('qs', '')
        face_prompt = params.get('face_prompt', params.get('image_hint', ''))
        face_resolution = int(params.get('face_resolution', 1024))
        # 转换 sampler 格式：前端可能使用小写或下划线格式，需要转换为 Gradio API 格式
        sampler_map = {
            'dpmpp_2m': 'DPMPP2M',
            'dpmpp_sde_karras': 'DPMPP2M SDE Karras',
            'euler_a': 'Euler a',
        }
        sampler_raw = params.get('sampler', 'DPMPP2M')
        # 如果已经是 Gradio API 格式，直接使用；否则转换
        if isinstance(sampler_raw, str):
            sampler = sampler_map.get(sampler_raw.lower(), sampler_raw)
        else:
            sampler = 'DPMPP2M'
        save_captions = bool(params.get('save_captions', True))
        apply_bg = bool(params.get('apply_bg', False))
        apply_face = bool(params.get('apply_face', False))
        apply_llava = bool(params.get('apply_llava', False))
        apply_ultra_old = bool(params.get('apply_supir', True))  # 兼容旧参数
        apply_ultra = bool(params.get('apply_ultra', apply_ultra_old))
        auto_unload_llava = bool(params.get('auto_unload_llava', False))
        batch_process_folder = params.get('batch_process_folder', '')
        temperature = float(params.get('temperature', 0.2))
        top_p = float(params.get('top_p', 0.7))
        num_images = int(params.get('num_images', 1))
        llava_question = params.get('llava_question',
                                    'Describe this image and its style in a very detailed manner. The image is a realistic photography, not an art painting.')
        fn_index = int(params.get('fn_index', 11))
        trigger_id = int(params.get('trigger_id', 56))
        use_sync = bool(params.get('use_sync', True))

        logs.append('开始调用 Ultra 重绘服务...')
        logger.info(
            f'Ultra 重绘参数: prompt={prompt[:50]}, num_samples={num_samples}, upscale={upscale}, style={style}, model={model}')

        # 验证输出像素是否超过限制（10 百万像素）
        validation_passed = False
        try:
            from PIL import Image
            input_image_path = Path(image_path)

            # 尝试多种方式读取图片
            img = None
            if input_image_path.exists():
                try:
                    img = Image.open(input_image_path)
                    img.verify()  # 验证图片完整性
                    img = Image.open(input_image_path)  # 重新打开（verify 后需要重新打开）
                except Exception as e:
                    logger.warning(f"无法读取图片文件 {image_path}: {str(e)}")
                    # 尝试使用不同的方式打开
                    try:
                        with open(input_image_path, 'rb') as f:
                            img = Image.open(f)
                            img.load()  # 强制加载图片数据
                    except Exception as e2:
                        logger.error(f"所有方式都无法读取图片文件 {image_path}: {str(e2)}")
                        raise

            if img:
                width_org, height_org = img.size

                # 计算输出尺寸（考虑 upscale 和最小 1024 像素的要求）
                width = width_org * upscale
                height = height_org * upscale

                # 确保两个维度都至少是 1024 像素
                if min(width, height) < 1024:
                    do_upscale_factor = 1024 / min(width, height)
                    width *= do_upscale_factor
                    height *= do_upscale_factor

                # 计算输出像素（百万像素）
                output_megapixels = (width * height) / 1e6

                # 检查是否超过 10 百万像素限制
                if output_megapixels > 10:
                    error_msg = (
                        f"输出像素超限！\n"
                        f"输入分辨率: {int(width_org)}x{int(height_org)} px ({width_org * height_org / 1e6:.2f} 百万像素)\n"
                        f"估计输出分辨率: {int(width)}x{int(height)} px ({output_megapixels:.2f} 百万像素)\n"
                        f"限制: 输出范围不超出 10 百万像素\n"
                        f"建议: 请减小高档大小（当前: {upscale}），或使用更小的输入图片"
                    )
                    logs.append(error_msg)
                    logger.warning(error_msg)
                    return False, {
                        'success': False,
                        'message': error_msg,
                        'logs': logs
                    }
                else:
                    logs.append(f'输出分辨率验证通过: {int(width)}x{int(height)} px ({output_megapixels:.2f} 百万像素)')
                    logger.info(f'输出分辨率验证通过: {int(width)}x{int(height)} px ({output_megapixels:.2f} 百万像素)')
                    validation_passed = True
        except Exception as e:
            error_msg = f"无法验证输出像素: {str(e)}"
            logger.warning(error_msg)
            logs.append(f"警告: {error_msg}，将继续处理，但可能因输出像素超限而失败")
            # 如果验证失败，记录警告但继续处理（可能是服务器路径，无法读取）
            # 如果后续 Gradio 返回错误，会在错误处理中捕获

        # 调用 Ultra API（完整版）
        processed_images, generated_prompt = client.repaint_image(
            image_path=image_path,
            username=username,
            prompt=style,  # 风格作为 prompt
            a_prompt=a_prompt,
            n_prompt=n_prompt,
            num_samples=num_samples,
            upscale=upscale,
            edm_steps=edm_steps,
            s_stage1=s_stage1,
            s_stage2=s_stage2,
            s_cfg=s_cfg,
            seed=seed,
            random_seed=random_seed,
            s_churn=s_churn,
            s_noise=s_noise,
            color_fix_type=color_fix_type,
            diff_dtype=diff_dtype,
            ae_dtype=ae_dtype,
            gamma_correction=gamma_correction,
            linear_cfg=linear_cfg,
            linear_s_stage2=linear_s_stage2,
            spt_linear_cfg=spt_linear_cfg,
            spt_linear_s_stage2=spt_linear_s_stage2,
            model_select=model_select,
            style=style,
            model=model,
            main_prompt=main_prompt,
            qs=qs,
            face_prompt=face_prompt,
            face_resolution=face_resolution,
            sampler=sampler,
            save_captions=save_captions,
            apply_bg=apply_bg,
            apply_face=apply_face,
            apply_llava=apply_llava,
            apply_supir=apply_ultra,
            auto_unload_llava=auto_unload_llava,
            batch_process_folder=batch_process_folder,
            temperature=temperature,
            top_p=top_p,
            num_images=num_images,
            llava_question=llava_question,
            fn_index=fn_index,
            trigger_id=trigger_id,
            use_sync=use_sync,
            timeout=timeout
        )

        # 如果启用了 LLaVA 并生成了提示词，记录日志
        if apply_llava and generated_prompt:
            logs.append(f'LLaVA 生成的提示词: {generated_prompt}')
            logger.info(f'LLaVA 生成的提示词: {generated_prompt}')
        elif apply_llava:
            logs.append('LLaVA 提示词生成完成，但未从返回结果中提取到提示词')
            logger.info('LLaVA 提示词生成完成，但未从返回结果中提取到提示词')

        # 保存处理后的图片
        for i, img_array in enumerate(processed_images):
            try:
                # 生成保存路径（使用UUID格式避免中文和特殊字符问题）
                if num_samples == 1:
                    filename = _generate_uuid_filename('重绘.png', username, 'repaint')
                else:
                    filename = _generate_uuid_filename(f'重绘_{i + 1}.png', username, 'repaint')
                save_path = output_dir / filename

                # 将 numpy array 转换为 PIL Image 并保存
                img = Image.fromarray(img_array)
                img.save(save_path, 'PNG')

                output_paths.append(str(save_path))
                # logs.append(f'第 {i+1} 张图片保存成功: {save_path.name}')
                logger.info(f'Ultra 重绘完成: {save_path}')
            except Exception as e:
                logger.error(f'保存第 {i + 1} 张图片失败: {str(e)}')
                logs.append(f'保存第 {i + 1} 张图片失败: {str(e)}')

        if not output_paths:
            return False, {
                'success': False,
                'message': '处理完成但未保存任何图片',
                'logs': logs
            }

        # 备份原图
        backup_path = None
        try:
            # 使用 AI/uploads_repaint 目录作为备份目录
            upload_dir = Path(
                settings.FILE_PATHS.get('uploads_repaint', settings.FILE_PATHS['repaint'])) / safe_username
            upload_dir.mkdir(parents=True, exist_ok=True)
            source_path = Path(image_path)

            # 检查源文件是否存在
            if not source_path.exists():
                logger.warning(f"备份原图失败: 源文件不存在 - {image_path}")
            else:
                backup_path = upload_dir / source_path.name
                # 如果源文件和目标文件是同一个文件，跳过复制
                if source_path.resolve() != backup_path.resolve():
                    shutil.copy(source_path, backup_path)
                    logger.info(f"原图备份成功: {backup_path}")
                else:
                    logger.info(f"原图已在备份目录，无需重复备份: {backup_path}")
        except Exception as e:
            logger.warning(f"备份原图失败: {e}")

        logs.append(f'重绘完成: 成功生成 {len(output_paths)} 张图片')
        return True, {
            'success': True,
            'output_path': output_paths[0],  # 兼容单张格式
            'output_paths': output_paths if len(output_paths) > 1 else None,
            'backup_path': str(backup_path) if backup_path and backup_path.exists() else '',
            'message': f'成功生成 {len(output_paths)} 张重绘图片',
            'logs': logs,
            'generated_prompt': generated_prompt if apply_llava else None  # 返回生成的提示词
        }

    except SupirError as e:
        error_msg = f'Ultra 服务错误: {str(e)}'
        logger.error(error_msg)
        logs.append(error_msg)
        return False, {
            'success': False,
            'message': error_msg,
            'logs': logs
        }
    except Exception as e:
        error_msg = f'重绘处理失败: {str(e)}'
        logger.error(error_msg, exc_info=True)
        logs.append(error_msg)
        return False, {
            'success': False,
            'message': error_msg,
            'logs': logs
        }


def call_extract_advanced_service(image_path, username, prompt, count=1,
                                  aspect_ratio="1:1", resolution="2K", task_no=1, prompts=None):
    """
    调用进阶版AI提取服务 - 使用Gemini原生格式，支持分辨率指定

    Args:
        image_path: 输入图片路径
        username: 用户名
        prompt: 提示词
        count: 生成数量 (1, 2, 4)
        aspect_ratio: 宽高比 (1:1, 16:9, 9:16, 4:3, 3:4, 3:2, 2:3, 21:9, 5:4, 4:5)
        resolution: 分辨率 (1K, 2K, 4K)
        task_no: 任务编号

    Returns:
        (成功标志, 结果字典)
    """
    # 获取Gemini服务配置
    service_cfg = settings.AI_SERVICES.get('gemini_native', {})
    api_key = service_cfg.get('api_key', '')
    api_url = service_cfg.get('url', '')

    if not api_key:
        logger.error("Gemini原生API密钥未配置")
        return False, {
            'success': False,
            'message': 'Gemini原生API密钥未配置',
            'logs': ['Gemini原生API密钥未配置']
        }

    # 设置输出目录
    safe_username = sanitize_for_path(username)
    output_dir = Path(settings.FILE_PATHS['extract_advanced']) / safe_username
    output_dir.mkdir(parents=True, exist_ok=True)

    logs = []

    try:
        # 初始化Gemini原生生成器
        generator = GeminiNativeImageGenerator(api_key=api_key, api_url=api_url)

        # 准备提示词列表
        if prompts and len(prompts) == count:
            prompt_list = prompts
            logs.append('开始使用Gemini原生API进行高级提取（使用4个不同提示词）...')
            logs.append(f'分辨率: {resolution}, 宽高比: {aspect_ratio}, 生成数量: {count}')
            for i, p in enumerate(prompt_list, 1):
                logs.append(f'提示词{i}: {p[:50]}...')
        else:
            prompt_list = None
        logs.append('开始使用Gemini原生API进行高级提取...')
        logs.append(f'分辨率: {resolution}, 宽高比: {aspect_ratio}, 生成数量: {count}')

        # 调用生成服务，增加整体重试机制，防止偶发网络错误直接导致失败
        max_retries = int(os.getenv('GEMINI_NATIVE_MAX_RETRIES', '3') or 3)
        last_message = ''
        success = False
        output_paths: List[str] = []

        for attempt in range(1, max_retries + 1):
            logs.append(f'第 {attempt}/{max_retries} 次尝试调用Gemini原生API...')
            logger.info(f'高级提取第 {attempt}/{max_retries} 次整体调用Gemini原生API')

            success, output_paths, message = generator.generate_image_with_resolution(
                prompt=prompt,
                output_dir=str(output_dir),
                image_path=image_path,
                username=username,
                aspect_ratio=aspect_ratio,
                resolution=resolution,
                count=count,
                prompts=prompt_list  # 传递4个提示词
            )

            last_message = message

            if success and output_paths:
                logs.append(f'第 {attempt} 次调用成功: {message}')
                logger.info(f'高级提取调用在第 {attempt} 次重试时成功: {message}')
                break
            else:
                logs.append(f'第 {attempt} 次调用失败: {message}')
                logger.warning(f'高级提取调用第 {attempt} 次失败: {message}')
                if attempt < max_retries:
                    # 短暂等待再重试，避免瞬时网络抖动
                    time.sleep(2)

        if success and output_paths:
            logs.append(f'生成成功: {last_message}')

            # 备份原图
            backup_path = None
            try:
                # 使用 AI/uploads_extract_advanced 目录作为备份目录
                upload_dir = Path(settings.FILE_PATHS.get('uploads_extract_advanced',
                                                          settings.FILE_PATHS['extract_advanced'])) / safe_username
                upload_dir.mkdir(parents=True, exist_ok=True)
                source_path = Path(image_path)

                backup_filename = _generate_uuid_filename(source_path.name, username, "原图备份")
                backup_path = upload_dir / backup_filename
                shutil.copy2(source_path, backup_path)
            except Exception as e:
                logger.warning(f'备份原图失败: {str(e)}')
                logs.append(f'备份原图失败: {str(e)}')

            # 转换路径为相对路径（用于前端访问）
            converted_paths = []
            for path in output_paths:
                converted_path = _convert_path_to_url(path)
                converted_paths.append(converted_path)

            converted_backup = _convert_path_to_url(str(backup_path)) if backup_path else ''

            result = {
                'success': True,
                'message': message,
                'logs': logs
            }

            # 根据生成数量返回不同的结果格式
            if count > 1:
                result['output_paths'] = converted_paths
            else:
                result['output_path'] = converted_paths[0] if converted_paths else ''

            if converted_backup:
                result['backup_path'] = converted_backup

            return True, result
        else:
            error_msg = f'Gemini原生API生成失败: {last_message or "未知错误"}（已重试多次）'
            logs.append(error_msg)
            return False, {
                'success': False,
                'message': error_msg,
                'logs': logs
            }

    except Exception as e:
        error_msg = f'高级提取处理失败: {str(e)}'
        logger.error(error_msg, exc_info=True)
        logs.append(error_msg)
        return False, {
            'success': False,
            'message': error_msg,
            'logs': logs
        }
