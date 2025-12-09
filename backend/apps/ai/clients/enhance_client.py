"""
Ultra client that calls the Ultra Gradio API for image repainting.
"""
from __future__ import annotations

import os
import io
import base64
import json
import time
import uuid
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List
from PIL import Image
import numpy as np
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logger = logging.getLogger(__name__)


class SupirError(RuntimeError):
    """Custom error for SUPIR client failures."""


class SupirClient:
    """Client for calling SUPIR Gradio API."""
    
    def __init__(self, base_url: str, verify: Optional[bool] = None):
        """
        初始化 SUPIR 客户端
        
        Args:
            base_url: SUPIR Gradio API 地址，例如 'https://a1.zifeiyuai.top:2345'
            verify: 是否验证 SSL 证书，默认为 None（从环境变量读取）
        """
        self.base_url = (base_url or "").rstrip("/") or "https://a1.zifeiyuai.top:2345"
        self.session = requests.Session()
        
        if verify is None:
            verify_env = os.getenv("AI_SERVICE_REPAINT_VERIFY", "").strip().lower()
            verify = verify_env in ("1", "true", "yes")
        self.session.verify = verify
        
        # 默认不走系统代理，避免 VPN/环境变量劫持上传请求；如需启用可设置 AI_SERVICE_REPAINT_USE_PROXY=1
        use_proxy_env = os.getenv("AI_SERVICE_REPAINT_USE_PROXY", "").strip().lower()
        if use_proxy_env in ("1", "true", "yes"):
            self.session.trust_env = True
            self.session.proxies = None
        else:
            self.session.trust_env = False
            self.session.proxies = {"http": None, "https": None}
        
        # Gradio API 端点
        self.predict_url = f"{self.base_url}/api/predict/"
    
    def repaint_image(
        self,
        image_path: str,
        username: str = "游客",
        prompt: str = "",
        a_prompt: str = "",
        n_prompt: str = "",
        num_samples: int = 1,
        upscale: int = 2,
        edm_steps: int = 45,
        s_stage1: float = -1.0,
        s_stage2: float = 1.0,
        s_cfg: float = 4.0,
        seed: int = -1,
        random_seed: bool = False,
        s_churn: int = 5,
        s_noise: float = 1.003,
        color_fix_type: str = "Wavelet",
        diff_dtype: str = "fp16",
        ae_dtype: str = "bf16",
        gamma_correction: float = 1.0,
        linear_cfg: bool = True,
        linear_s_stage2: bool = False,
        spt_linear_cfg: float = 3.0,
        spt_linear_s_stage2: float = 0.0,
        model_select: str = "v0-Q",
        style: str = "通用风格",
        model: str = "2.相似度重绘模型_v4.0.safetensors",
        main_prompt: str = "",
        qs: str = "",
        face_prompt: str = "",
        face_resolution: int = 1024,
        sampler: str = "DPMPP2M",
        save_captions: bool = True,
        apply_bg: bool = False,
        apply_face: bool = False,
        apply_llava: bool = False,
        apply_supir: bool = True,
        auto_unload_llava: bool = False,
        batch_process_folder: str = "",
        temperature: float = 0.2,
        top_p: float = 0.7,
        num_images: int = 1,
        llava_question: str = "",
        fn_index: int = 11,
        trigger_id: int = 56,
        use_sync: bool = True,
        timeout: int = 1200,  # 20分钟超时，适应高清重绘的较长处理时间
    ) -> tuple[List[np.ndarray], Optional[str]]:
        """
        调用 Ultra API 进行图像重绘（完整版 API，fn_index=11）
        
        Args:
            image_path: 输入图片路径
            username: 用户名
            prompt: 提示词（风格）
            a_prompt: 正向提示词
            n_prompt: 反向提示词
            num_samples: 生成数量
            upscale: 放大倍数
            edm_steps: 重绘步数
            s_stage1: 第一阶段重绘强度
            s_stage2: 第二阶段重绘强度
            s_cfg: Text Guidance Scale
            seed: 随机种子（-1 表示随机）
            random_seed: 是否使用随机种子
            s_churn: S-抖动器
            s_noise: S-噪点
            color_fix_type: 颜色修复类型（None/AdaIn/Wavelet）
            diff_dtype: 扩散数据类型（fp32/fp16/bf16）
            ae_dtype: 自动编码器数据类型（fp32/bf16）
            gamma_correction: Gamma 校正
            linear_cfg: 线性 CFG
            linear_s_stage2: 线性阶段2引导
            spt_linear_cfg: CFG 起始点
            spt_linear_s_stage2: 阶段2引导起始点
            model_select: 模型选择（v0-Q/v0-F）
            style: 风格预设
            model: 模型文件
            main_prompt: 主提示词
            qs: 问题描述
            face_prompt: 面部提示词
            face_resolution: 面部分辨率
            sampler: 采样器
            save_captions: 是否保存描述
            apply_bg: 是否应用背景
            apply_face: 是否应用面部
            apply_llava: 是否应用 LLaVA
            apply_supir: 是否应用 Ultra
            auto_unload_llava: 是否自动卸载 LLaVA
            batch_process_folder: 批量处理文件夹
            temperature: LLaVA 温度
            top_p: LLaVA Top-P
            num_images: 图片数量
            llava_question: LLaVA 问题
            fn_index: Gradio 函数索引（默认 11）
            trigger_id: 触发器 ID
            use_sync: 是否使用同步 API
            timeout: 超时时间（秒）
        
        Returns:
            tuple: (处理后的图片列表（numpy array 格式）, 生成的提示词（如果 apply_llava=True）)
        
        Raises:
            SupirError: 调用失败时抛出异常
        """
        path = Path(image_path)
        is_local_file = path.exists()
        
        # 智能判断：如果文件不存在于本地，可能是 Gradio 服务器路径
        # 例如：J:/zfy/image.jpg 是 Gradio 服务器上的路径
        if not is_local_file:
            # 假设是 Gradio 服务器路径，直接使用
            final_image_path = image_path
        else:
            # 本地文件，需要上传到 Gradio
            # 生成 upload_id（Gradio 上传 API 需要）
            upload_id = str(uuid.uuid4()).replace("-", "")[:13]
            upload_url = f"{self.base_url}/upload?upload_id={upload_id}"
            
            try:
                # 读取图片并上传
                # 根据文件扩展名确定 MIME 类型
                ext = path.suffix.lower()
                mime_types = {
                    ".jpg": "image/jpeg",
                    ".jpeg": "image/jpeg",
                    ".png": "image/png",
                    ".gif": "image/gif",
                    ".webp": "image/webp",
                    ".bmp": "image/bmp",
                }
                mime_type = mime_types.get(ext, "image/png")
                
                with open(path, "rb") as f:
                    files = {
                        "files": (path.name, f, mime_type)
                    }
                    upload_response = self.session.post(
                        upload_url,
                        files=files,
                        timeout=60
                    )
                
                if upload_response.status_code != 200:
                    raise SupirError(f"上传图片失败，状态码: {upload_response.status_code}, 响应: {upload_response.text[:200]}")
                
                upload_result = upload_response.json()

                logger.info(f"AI重绘返回结果{upload_result}")
                
                # Gradio 上传 API 可能返回两种格式：
                # 1. 直接返回字符串数组: ['J:/zfy/...']
                # 2. 返回对象: {"data": [{"name": "...", ...}]}
                uploaded_file_path = None
                
                if isinstance(upload_result, list):
                    # 格式1: 直接是字符串数组
                    if len(upload_result) > 0 and isinstance(upload_result[0], str):
                        uploaded_file_path = upload_result[0]
                    else:
                        raise SupirError(f"上传图片返回格式错误（数组格式）: {upload_result}")
                elif isinstance(upload_result, dict):
                    # 格式2: 包含 data 字段的对象
                    if "data" in upload_result and upload_result["data"]:
                        if isinstance(upload_result["data"][0], str):
                            uploaded_file_path = upload_result["data"][0]
                        elif isinstance(upload_result["data"][0], dict):
                            uploaded_file_path = upload_result["data"][0].get("name") or upload_result["data"][0].get("file_name")
                        else:
                            raise SupirError(f"上传图片返回格式错误（对象格式）: {upload_result}")
                    else:
                        raise SupirError(f"上传图片返回格式错误（缺少 data）: {upload_result}")
                else:
                    raise SupirError(f"上传图片返回格式错误（未知格式）: {upload_result}")
                
                if not uploaded_file_path:
                    raise SupirError("无法获取上传后的文件路径")
                
                # 使用上传后的路径
                final_image_path = uploaded_file_path
                
            except requests.exceptions.RequestException as e:
                raise SupirError(f"上传图片到 Gradio 失败: {str(e)}")
        
        # 构建 Gradio API 请求参数
        # stage2_process 函数的参数顺序（根据 gradio_demo.py）
        # Gradio API 可以接受文件对象（字典格式）或 numpy array（作为列表）
        # 优先使用上传后的路径构造文件对象
        try:
            # 构造 Gradio 文件对象格式
            # 如果是从本地上传的，使用上传后的路径；如果是服务器路径，直接使用
            file_name = os.path.basename(final_image_path) if final_image_path else path.name
            ext = os.path.splitext(file_name)[1].lower() if file_name else '.png'
            mime_types = {
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.gif': 'image/gif',
                '.webp': 'image/webp',
                '.bmp': 'image/bmp',
            }
            mime_type = mime_types.get(ext, 'image/png')
            
            # 获取文件大小（如果是本地文件）
            file_size = path.stat().st_size if is_local_file and path.exists() else 0
            
            # 构造 Gradio 文件对象
            file_data = {
                "path": final_image_path,
                "url": f"{self.base_url}/file={final_image_path}",
                "orig_name": file_name,
                "size": file_size,
                "mime_type": mime_type,
                "meta": {"_type": "gradio.FileData"}
            }
            
            # 使用上传后的路径构造的文件对象
            input_image = file_data
            
            # 构建完整的数据数组（按照 fn_index=11 的参数顺序）
            data = [
                file_data,                    # src_file
                username,                     # current_user
                face_resolution,              # face_resolution
                style,                        # prompt (风格)
                model,                        # ckpt_select
                main_prompt,                  # main_prompt
                qs,                           # qs
                a_prompt,                     # a_prompt
                n_prompt,                     # n_prompt
                face_prompt,                  # face_prompt
                upscale,                      # upscale
                edm_steps,                    # edm_steps
                s_cfg,                        # s_cfg
                seed,                         # seed
                random_seed,                  # random_seed
                s_stage2,                     # s_stage2
                s_stage1,                     # s_stage1
                sampler,                      # sampler
                s_churn,                      # s_churn
                s_noise,                      # s_noise
                save_captions,                # save_captions
                spt_linear_cfg,               # spt_linear_CFG
                spt_linear_s_stage2,          # spt_linear_s_stage2
                apply_bg,                     # apply_bg
                apply_face,                   # apply_face
                apply_llava,                  # apply_llava
                apply_supir,                  # apply_supir
                auto_unload_llava,            # auto_unload_llava
                batch_process_folder,         # batch_process_folder
                diff_dtype,                   # diff_dtype
                ae_dtype,                     # ae_dtype
                color_fix_type,               # color_fix_type
                model_select,                 # model_select
                linear_cfg,                   # linear_CFG
                linear_s_stage2,              # linear_s_stage2
                False,                        # make_comparison_video
                "mp4",                        # output_video_format
                0.6,                          # output_video_quality
                "",                           # outputs_folder
                temperature,                  # temperature
                top_p,                        # top_p
                num_images,                   # num_images
                num_samples,                  # num_samples
                "5",                          # video_duration
                0,                            # video_end
                "30",                         # video_fps
                "1080",                       # video_height
                0,                            # video_start
                "1920",                       # video_width
            ]
            
            # 构建请求载荷
            if use_sync:
                # 使用同步 API
                url = self.predict_url
                payload = {
                    "data": data,
                    "fn_index": fn_index,
                    "session_hash": None,
                }
            else:
                # 使用队列 API（异步）
                url = f"{self.base_url}/queue/join"
                payload = {
                    "data": data,
                    "event_data": None,
                    "fn_index": fn_index,
                    "trigger_id": trigger_id,
                    "session_hash": None,
                }
            
            # 设置请求头
            headers = {
                "accept": "*/*",
                "accept-language": "zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7",
                "cache-control": "no-cache",
                "content-type": "application/json",
                "origin": self.base_url,
                "pragma": "no-cache",
                "referer": f"{self.base_url}/",
                "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36"
            }
            
            # 调用 Gradio API
            response = self.session.post(
                url,
                json=payload,
                timeout=timeout,
                headers=headers
            )
            
            if response.status_code != 200:
                raise SupirError(f"API 调用失败，状态码: {response.status_code}")
            
            # 解析 JSON 响应，确保 result 被正确定义
            try:
                result = response.json()
            except (json.JSONDecodeError, ValueError) as e:
                raise SupirError(f"解析 API 响应 JSON 失败: {str(e)}, 响应内容: {response.text[:200]}")

            logger.info(f"AI重绘返回结果: {result}")
            
            # 检查 result 是否为 None
            if result is None:
                raise SupirError("API 返回了空结果")
            
            # Gradio API 返回格式：{"data": [results, event_id, fb_score, fb_text]}
            if not isinstance(result, dict):
                raise SupirError(f"API 返回格式错误，期望字典但得到: {type(result)}")
            
            if "data" not in result:
                raise SupirError(f"API 返回格式错误，缺少 'data' 字段: {result}")
            
            output_data = result["data"]
            
            # 如果是异步请求，可能返回 event_id
            if isinstance(result, dict) and "event_id" in result and "data" not in result:
                raise SupirError("收到异步请求 event_id，但当前实现仅支持同步 API")
            
            # 第一个元素是结果列表
            if not output_data or len(output_data) == 0:
                raise SupirError("API 未返回处理结果")
            
            # fn_index=11 的返回格式：第一个元素通常是处理后的图片路径或文件对象
            # 需要根据实际返回格式解析
            first_result = output_data[0]

            logger.info(f"AI重绘返回结果{first_result}")

            # 检查是否是错误响应（Gradio 可能返回包含错误信息的 JSON 字符串）
            if isinstance(first_result, str):
                # 尝试解析为 JSON，检查是否包含错误信息
                try:
                    error_data = json.loads(first_result)
                    if isinstance(error_data, dict) and "error" in error_data:
                        error_msg = error_data.get("error", "未知错误")
                        raise SupirError(f"Gradio 服务错误: {error_msg}")
                except (json.JSONDecodeError, TypeError):
                    # 不是 JSON 格式，继续正常处理
                    pass
            
            processed_images = []
            
            # 处理返回结果（可能是文件路径、文件对象或图片数组）
            if isinstance(first_result, str):
                # 如果是文件路径字符串
                file_path = first_result
                # 处理 file= 格式的路径，转换为完整 URL
                if file_path.startswith('file='):
                    file_path = f"{self.base_url}/{file_path}"
                
                if file_path.startswith('http') or os.path.exists(file_path):
                    # 下载或读取图片
                    if file_path.startswith('http'):
                        img_resp = self.session.get(file_path, timeout=60)
                        img_resp.raise_for_status()
                        img_bytes = img_resp.content
                    else:
                        with open(file_path, 'rb') as f:
                            img_bytes = f.read()
                    
                    img = Image.open(io.BytesIO(img_bytes))
                    if img.mode != 'RGB':
                        img = img.convert('RGB')
                    img_array = np.array(img, dtype=np.uint8)
                    processed_images.append(img_array)
                else:
                    raise SupirError(f"无法解析返回的文件路径: {first_result[:100]}")
            elif isinstance(first_result, dict):
                # 如果是文件对象（包含 path 字段）
                file_path = first_result.get('path') or first_result.get('name') or first_result.get('file_name')
                
                # 如果没有找到 path，检查是否有 label 字段（可能包含 JSON 字符串）
                if not file_path and 'label' in first_result:
                    label_value = first_result.get('label')
                    if isinstance(label_value, str):
                        try:
                            # 尝试解析 label 中的 JSON 字符串
                            label_data = json.loads(label_value)
                            if isinstance(label_data, dict):
                                # 首先检查是否有错误信息
                                if 'error' in label_data:
                                    error_msg = label_data.get('error', '未知错误')
                                    raise SupirError(f"Gradio 服务返回错误: {error_msg}")
                                
                                # 然后检查是否有图片 URL
                                if 'image_urls' in label_data:
                                    image_urls = label_data.get('image_urls', [])
                                    if image_urls and len(image_urls) > 0:
                                        # 取第一个图片 URL
                                        file_path = image_urls[0]
                                        # 如果是 file= 格式，转换为完整 URL
                                        if file_path.startswith('file='):
                                            file_path = f"{self.base_url}/{file_path}"
                        except SupirError:
                            # 重新抛出 SupirError
                            raise
                        except (json.JSONDecodeError, TypeError, KeyError) as e:
                            logger.warning(f"解析 label JSON 失败: {e}, label: {label_value[:100] if isinstance(label_value, str) else label_value}")
                
                if file_path:
                    # 处理 file= 格式的路径，转换为完整 URL
                    if file_path.startswith('file='):
                        file_path = f"{self.base_url}/{file_path}"
                    
                    if file_path.startswith('http'):
                        img_resp = self.session.get(file_path, timeout=60)
                        img_resp.raise_for_status()
                        img_bytes = img_resp.content
                    elif os.path.exists(file_path):
                        with open(file_path, 'rb') as f:
                            img_bytes = f.read()
                    else:
                        raise SupirError(f"文件路径不存在或无法访问: {file_path}")
                    
                    img = Image.open(io.BytesIO(img_bytes))
                    if img.mode != 'RGB':
                        img = img.convert('RGB')
                    img_array = np.array(img, dtype=np.uint8)
                    processed_images.append(img_array)
                else:
                    raise SupirError(f"文件对象中未找到路径: {first_result}")
            elif isinstance(first_result, list):
                # 如果是列表，遍历处理每个元素
                for i, img_data in enumerate(first_result):
                    try:
                        if isinstance(img_data, str):
                            # 文件路径
                            file_path = img_data
                            # 处理 file= 格式的路径，转换为完整 URL
                            if file_path.startswith('file='):
                                file_path = f"{self.base_url}/{file_path}"
                            
                            if file_path.startswith('http'):
                                img_resp = self.session.get(file_path, timeout=60)
                                img_resp.raise_for_status()
                                img_bytes = img_resp.content
                            elif os.path.exists(file_path):
                                with open(file_path, 'rb') as f:
                                    img_bytes = f.read()
                            else:
                                continue  # 跳过无效路径
                            
                            img = Image.open(io.BytesIO(img_bytes))
                            if img.mode != 'RGB':
                                img = img.convert('RGB')
                            img_array = np.array(img, dtype=np.uint8)
                            processed_images.append(img_array)
                        elif isinstance(img_data, dict):
                            # 文件对象
                            file_path = img_data.get('path') or img_data.get('name') or img_data.get('file_name')
                            
                            # 如果没有找到 path，检查是否有 label 字段（可能包含 JSON 字符串）
                            if not file_path and 'label' in img_data:
                                label_value = img_data.get('label')
                                if isinstance(label_value, str):
                                    try:
                                        # 尝试解析 label 中的 JSON 字符串
                                        label_data = json.loads(label_value)
                                        if isinstance(label_data, dict):
                                            # 首先检查是否有错误信息
                                            if 'error' in label_data:
                                                error_msg = label_data.get('error', '未知错误')
                                                raise SupirError(f"Gradio 服务返回错误: {error_msg}")
                                            
                                            # 然后检查是否有图片 URL
                                            if 'image_urls' in label_data:
                                                image_urls = label_data.get('image_urls', [])
                                                if image_urls and len(image_urls) > 0:
                                                    # 取第一个图片 URL
                                                    file_path = image_urls[0]
                                                    # 如果是 file= 格式，转换为完整 URL
                                                    if file_path.startswith('file='):
                                                        file_path = f"{self.base_url}/{file_path}"
                                    except SupirError:
                                        # 重新抛出 SupirError
                                        raise
                                    except (json.JSONDecodeError, TypeError, KeyError) as e:
                                        logger.warning(f"解析 label JSON 失败: {e}, label: {label_value[:100] if isinstance(label_value, str) else label_value}")
                            
                            if file_path:
                                # 处理 file= 格式的路径，转换为完整 URL
                                if file_path.startswith('file='):
                                    file_path = f"{self.base_url}/{file_path}"
                                
                                if file_path.startswith('http'):
                                    img_resp = self.session.get(file_path, timeout=60)
                                    img_resp.raise_for_status()
                                    img_bytes = img_resp.content
                                elif os.path.exists(file_path):
                                    with open(file_path, 'rb') as f:
                                        img_bytes = f.read()
                                else:
                                    continue  # 跳过无效路径
                                
                                img = Image.open(io.BytesIO(img_bytes))
                                if img.mode != 'RGB':
                                    img = img.convert('RGB')
                                img_array = np.array(img, dtype=np.uint8)
                                processed_images.append(img_array)
                        elif isinstance(img_data, list):
                            # 嵌套列表（numpy array）
                            img_array = np.array(img_data, dtype=np.uint8)
                            if len(img_array.shape) == 3:
                                processed_images.append(img_array)
                    except Exception as e:
                        logger.warning(f"解析第 {i+1} 个结果失败: {str(e)}")
                        continue
            else:
                raise SupirError(f"无法解析返回结果格式: {type(first_result)}")
            
            if not processed_images:
                raise SupirError("未生成任何处理后的图片")
            
            # 尝试从返回结果中提取生成的提示词
            generated_prompt = None
            if apply_llava:
                # 方法1: 从返回结果的其他元素中查找提示词
                if len(output_data) > 1:
                    for i, data_item in enumerate(output_data[1:], 1):
                        if isinstance(data_item, str):
                            # 尝试解析 JSON 字符串
                            try:
                                json_data = json.loads(data_item)
                                if isinstance(json_data, dict):
                                    # 检查是否有 caption 或 prompt 字段
                                    generated_prompt = json_data.get('caption') or json_data.get('prompt') or json_data.get('generated_prompt')
                                    if generated_prompt:
                                        logger.info(f"从返回结果的第 {i+1} 个元素中提取到提示词")
                                        break
                            except (json.JSONDecodeError, TypeError):
                                pass
                        elif isinstance(data_item, dict):
                            # 检查字典中是否有 caption 或 prompt 字段
                            generated_prompt = data_item.get('caption') or data_item.get('prompt') or data_item.get('generated_prompt')
                            if generated_prompt:
                                logger.info(f"从返回结果的第 {i+1} 个元素中提取到提示词")
                                break
                
                # 方法2: 尝试从保存的 caption 文件中读取
                # 提示词会被保存到与图片同名的 .txt 文件中（例如：图片是 xxx.png，提示词就是 xxx.txt）
                if not generated_prompt and processed_images:
                    # 从返回结果中获取第一个图片路径
                    first_result = output_data[0]
                    caption_file_path = None
                    
                    # 尝试从返回结果中提取图片路径
                    if isinstance(first_result, str):
                        # 处理 file= 格式的路径
                        if first_result.startswith('file='):
                            file_path = first_result[5:]  # 去掉 'file=' 前缀
                        else:
                            file_path = first_result
                        # 构造 caption 文件路径
                        caption_file_path = os.path.splitext(file_path)[0] + '.txt'
                    elif isinstance(first_result, dict):
                        # 从字典中提取路径
                        file_path = first_result.get('path') or first_result.get('name') or first_result.get('file_name')
                        if not file_path and 'label' in first_result:
                            label_value = first_result.get('label')
                            if isinstance(label_value, str):
                                try:
                                    label_data = json.loads(label_value)
                                    if isinstance(label_data, dict):
                                        # 首先检查是否有错误信息
                                        if 'error' in label_data:
                                            error_msg = label_data.get('error', '未知错误')
                                            raise SupirError(f"Gradio 服务返回错误: {error_msg}")
                                        
                                        # 然后检查是否有图片 URL
                                        if 'image_urls' in label_data:
                                            image_urls = label_data.get('image_urls', [])
                                            if image_urls and len(image_urls) > 0:
                                                file_path = image_urls[0]
                                                if file_path.startswith('file='):
                                                    file_path = file_path[5:]
                                except SupirError:
                                    # 重新抛出 SupirError
                                    raise
                                except (json.JSONDecodeError, TypeError, KeyError):
                                    pass
                        
                        if file_path:
                            caption_file_path = os.path.splitext(file_path)[0] + '.txt'
                    
                    # 尝试读取 caption 文件
                    if caption_file_path:
                        # 处理 file= 格式
                        if caption_file_path.startswith('file='):
                            caption_file_path = caption_file_path[5:]
                        
                        # 尝试多个可能的路径
                        possible_paths = [
                            caption_file_path,
                            os.path.join(os.path.dirname(image_path), os.path.basename(caption_file_path)) if image_path else None,
                        ]
                        
                        for cap_path in possible_paths:
                            if cap_path and os.path.exists(cap_path):
                                try:
                                    with open(cap_path, 'r', encoding='utf-8') as f:
                                        generated_prompt = f.read().strip()
                                    if generated_prompt:
                                        logger.info(f"从 caption 文件中读取到提示词: {cap_path}")
                                        break
                                except Exception as e:
                                    logger.warning(f"读取 caption 文件失败 {cap_path}: {str(e)}")
                
                # 方法3: 从 PNG 图片的元数据中读取提示词
                # 根据 gradio_demo.py，caption 会被保存到 PNG 图片的元数据中（使用 meta.add_text('caption', caption)）
                if not generated_prompt and processed_images:
                    try:
                        # 从返回结果中获取第一个图片路径
                        first_result = output_data[0]
                        image_file_path = None
                        
                        # 提取图片路径
                        if isinstance(first_result, str):
                            if first_result.startswith('file='):
                                image_file_path = first_result[5:]
                            else:
                                image_file_path = first_result
                        elif isinstance(first_result, dict):
                            image_file_path = first_result.get('path') or first_result.get('name') or first_result.get('file_name')
                            if not image_file_path and 'label' in first_result:
                                label_value = first_result.get('label')
                                if isinstance(label_value, str):
                                    try:
                                        label_data = json.loads(label_value)
                                        if isinstance(label_data, dict) and 'image_urls' in label_data:
                                            image_urls = label_data.get('image_urls', [])
                                            if image_urls and len(image_urls) > 0:
                                                image_file_path = image_urls[0]
                                                if image_file_path.startswith('file='):
                                                    image_file_path = image_file_path[5:]
                                    except (json.JSONDecodeError, TypeError, KeyError):
                                        pass
                        
                        # 尝试从图片元数据中读取 caption
                        if image_file_path:
                            # 处理 file= 格式
                            if image_file_path.startswith('file='):
                                image_file_path = image_file_path[5:]
                            
                            # 尝试读取图片并获取元数据
                            if image_file_path.startswith('http'):
                                # 如果是 HTTP URL，下载图片
                                img_resp = self.session.get(image_file_path, timeout=30)
                                img_resp.raise_for_status()
                                img_bytes = img_resp.content
                                img = Image.open(io.BytesIO(img_bytes))
                            elif os.path.exists(image_file_path):
                                # 如果是本地文件，直接打开
                                img = Image.open(image_file_path)
                            else:
                                img = None
                            
                            if img:
                                # 尝试从图片元数据中读取 caption
                                # PIL 的 PNG 元数据存储在 text 字典中
                                if hasattr(img, 'text') and isinstance(img.text, dict):
                                    generated_prompt = img.text.get('caption') or img.text.get('Caption')
                                    if generated_prompt:
                                        logger.info(f"从 PNG 图片元数据中读取到提示词: {image_file_path}")
                                
                                # 如果 text 属性不存在，尝试通过其他方式获取
                                if not generated_prompt:
                                    try:
                                        # 尝试获取所有元数据
                                        if hasattr(img, 'info') and isinstance(img.info, dict):
                                            generated_prompt = img.info.get('caption') or img.info.get('Caption')
                                            if generated_prompt:
                                                logger.info(f"从图片 info 中读取到提示词: {image_file_path}")
                                    except Exception as e:
                                        logger.debug(f"尝试从图片 info 读取元数据失败: {str(e)}")
                    except Exception as e:
                        logger.debug(f"从 PNG 图片元数据读取提示词失败: {str(e)}")
                
                # 如果仍然没有找到提示词，记录警告
                if not generated_prompt:
                    logger.warning("LLaVA 已启用，但未能从返回结果、caption 文件或图片元数据中提取到提示词")
            
            return processed_images, generated_prompt
            
        except requests.exceptions.Timeout:
            raise SupirError(f"请求超时（{timeout}秒），请稍后重试")
        except requests.exceptions.RequestException as e:
            raise SupirError(f"网络请求失败: {str(e)}")
        except json.JSONDecodeError as e:
            raise SupirError(f"解析 API 响应失败: {str(e)}")
        except Exception as e:
            if isinstance(e, SupirError):
                raise
            raise SupirError(f"调用 Ultra API 失败: {str(e)}")

