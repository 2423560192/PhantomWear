"""
AI功能视图
"""
import time
from typing import Optional

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
# 导入管理员权限（需要从admin app导入，因为可能在ai app中不存在）
try:
    from apps.admin.permissions import IsAdminUser
except ImportError:
    # 如果导入失败，创建一个简单的权限类
    from rest_framework.permissions import BasePermission
    class IsAdminUser(BasePermission):
        def has_permission(self, request, view):
            return (
                request.user and
                request.user.is_authenticated and
                (request.user.is_staff or request.user.is_superuser)
            )
from rest_framework.response import Response
from django.conf import settings
from django.http import FileResponse, Http404
from django.views.decorators.cache import cache_control
from django.utils import timezone
from django.db.models import Q
import logging
import re
from apps.scores.models import ScoreManager
from utils.helpers import sanitize_for_path
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
from . import services
from .models import AITask, PromptTemplate
from .serializers import PromptTemplateSerializer
from .prompt_templates import get_prompt, get_template_list
from .concurrency import enqueue_or_start_task, get_queue_snapshot_for_task, dispatch_queued_tasks
from .tasks import (
    process_extract_basic_task,
    process_extract_premium_task,
    process_repaint_task,
)
from .logging_utils import log_info, log_warning, log_error
# 注意：vectorize 任务通过队列系统（enqueue_or_start_task）调用，不需要直接导入
import os
from pathlib import Path
from urllib.parse import unquote, quote
import uuid
import requests

logger = logging.getLogger(__name__)


def _generate_uuid_filename(original_filename: str, username: str = None, prefix: str = None) -> str:
    """
    生成使用 UUID 的文件名，避免文件名中的特殊字符导致的编码问题
    
    Args:
        original_filename: 原始文件名
        username: 用户名（可选）
        prefix: 文件名前缀（可选）
    
    Returns:
        新的文件名，格式为：prefix_username_uuid.ext（如果提供了prefix和username）
        或：uuid.ext（如果没有提供prefix和username）
    """
    # 获取文件扩展名
    ext = Path(original_filename).suffix.lower() or '.png'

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


def _save_uploaded_image(
    image_file,
    base_dir: Path,
    username: Optional[str] = None,
    prefix: Optional[str] = None,
    use_username_subdir: bool = False,
) -> Path:
    """
    通用的上传图片保存工具：
    - 按需在 base_dir 下追加 username 子目录
    - 使用统一的 UUID 文件名生成规则
    - 返回最终的 Path
    """
    safe_username = sanitize_for_path(username) if username else None

    upload_dir = base_dir
    if use_username_subdir and safe_username:
        upload_dir = upload_dir / safe_username
    upload_dir.mkdir(parents=True, exist_ok=True)

    filename = _generate_uuid_filename(image_file.name, username or '', prefix)
    file_path = upload_dir / filename
    with open(file_path, 'wb') as f:
        for chunk in image_file.chunks():
            f.write(chunk)
    return file_path


def _deduct_score_or_error(
    user,
    *,
    cost: int,
    feature: str,
    extra: Optional[dict] = None,
    allow_zero: bool = False,
    insufficient_message: str = '积分不足'
):
    """
    通用的积分扣除工具：
    - 调用 ScoreManager.deduct_score
    - 如果失败，直接返回一个标准 Response（success=False, message=...）
    - 如果成功，返回 (after_score, None)
    """
    deduct_kwargs = {
        'username': user.username,
        'amount': cost,
        'feature': feature,
        'extra': extra or {},
    }
    if allow_zero:
        deduct_kwargs['allow_zero'] = allow_zero

    deduct_success, after_score, deduct_message = ScoreManager.deduct_score(**deduct_kwargs)
    if not deduct_success:
        return None, Response({
            'success': False,
            'message': deduct_message or insufficient_message
        }, status=status.HTTP_400_BAD_REQUEST)

    return after_score, None


def _upload_file_to_gradio(image_file_path: Path, base_url: str) -> str:
    """
    上传文件到 Gradio 服务器
    
    Args:
        image_file_path: 本地图片文件路径
        base_url: Gradio 服务器地址
    
    Returns:
        上传后的 Gradio 服务器文件路径
    
    Raises:
        Exception: 上传失败时抛出异常
    """
    # 生成 upload_id（Gradio 上传 API 需要）
    upload_id = str(uuid.uuid4()).replace("-", "")[:13]
    upload_url = f"{base_url}/upload?upload_id={upload_id}"

    # 创建 session（用于上传）
    session = requests.Session()
    session.verify = False

    # 支持代理配置：如果设置了 AI_SERVICE_REPAINT_USE_PROXY=1，则使用系统代理
    # 这对于内网映射到公网的情况很重要
    import os
    use_proxy_env = os.getenv("AI_SERVICE_REPAINT_USE_PROXY", "").strip().lower()
    if use_proxy_env in ("1", "true", "yes"):
        session.trust_env = True
        session.proxies = None  # 使用系统代理
    else:
        session.trust_env = False
        session.proxies = {'http': None, 'https': None}  # 禁用代理

    try:
        # 读取图片并上传
        with open(image_file_path, 'rb') as f:
            # 根据文件扩展名确定 MIME 类型
            ext = image_file_path.suffix.lower()
            mime_types = {
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.gif': 'image/gif',
                '.webp': 'image/webp',
                '.bmp': 'image/bmp',
            }
            mime_type = mime_types.get(ext, 'image/png')

            files = {
                'files': (image_file_path.name, f, mime_type)
            }
            upload_response = session.post(
                upload_url,
                files=files,
                timeout=60
            )

        if upload_response.status_code != 200:
            log_error(
                logger,
                'Gradio上传',
                'HTTP状态',
                '上传图片失败',
                status_code=upload_response.status_code,
                response_preview=upload_response.text[:200]
            )
            raise Exception(f"上传图片到 Gradio 失败，状态码: {upload_response.status_code}")

        upload_result = upload_response.json()

        # Gradio 上传 API 可能返回两种格式：
        # 1. 直接返回字符串数组: ['J:/zfy/...']
        # 2. 返回对象: {"data": [{"name": "...", ...}]}
        uploaded_file_path = None

        if isinstance(upload_result, list):
            # 格式1: 直接是字符串数组
            if len(upload_result) > 0 and isinstance(upload_result[0], str):
                uploaded_file_path = upload_result[0]
            else:
                log_error(
                    logger,
                    'Gradio上传',
                    '响应解析',
                    '上传图片返回格式错误（数组格式）',
                    raw_response=upload_result
                )
                raise Exception(f"上传图片返回格式错误: {upload_result}")
        elif isinstance(upload_result, dict):
            # 格式2: 包含 data 字段的对象
            if "data" in upload_result and upload_result["data"]:
                if isinstance(upload_result["data"][0], str):
                    uploaded_file_path = upload_result["data"][0]
                elif isinstance(upload_result["data"][0], dict):
                    uploaded_file_path = upload_result["data"][0].get("name") or upload_result["data"][0].get(
                        "file_name")
                else:
                    log_error(
                        logger,
                        'Gradio上传',
                        '响应解析',
                        '上传图片返回格式错误（对象格式）',
                        raw_response=upload_result
                    )
                    raise Exception(f"上传图片返回格式错误: {upload_result}")
            else:
                log_error(
                    logger,
                    'Gradio上传',
                    '响应解析',
                    '上传图片返回格式错误（缺少 data）',
                    raw_response=upload_result
                )
                raise Exception(f"上传图片返回格式错误: {upload_result}")
        else:
            log_error(
                logger,
                'Gradio上传',
                '响应解析',
                '上传图片返回格式错误（未知格式）',
                raw_response=upload_result
            )
            raise Exception(f"上传图片返回格式错误: {upload_result}")

        if not uploaded_file_path:
            log_error(
                logger,
                'Gradio上传',
                '响应解析',
                '无法获取上传后的文件路径'
            )
            raise Exception("无法获取上传后的文件路径")

        log_info(
            logger,
            'Gradio上传',
            '完成',
            '文件上传成功',
            path=uploaded_file_path
        )
        return uploaded_file_path

    except requests.exceptions.RequestException as e:
        log_error(
            logger,
            'Gradio上传',
            '请求异常',
            '上传图片失败',
            error=str(e)
        )
        raise Exception(f"上传图片到 Gradio 失败: {str(e)}")
    finally:
        session.close()


def _convert_path_to_url(file_path):
    """
    将本地文件路径转换为可访问的URL
    如果文件在 FILE_PATHS 中，返回 /api/ai/files/ 前缀的URL
    如果文件在 MEDIA_ROOT 中，返回 /media/ 前缀的URL
    """
    if not file_path:
        return None

    # 转换为字符串，处理 WindowsPath 等 Path 对象
    file_path_str = str(file_path)

    # 如果已经是URL，直接返回
    if file_path_str.startswith('http://') or file_path_str.startswith('https://'):
        return file_path_str

    # 检查是否在 MEDIA_ROOT 中
    media_root = getattr(settings, 'MEDIA_ROOT', '')
    if media_root:
        media_root_str = str(media_root)
        if file_path_str.startswith(media_root_str):
            relative_path = os.path.relpath(file_path_str, media_root_str)
            media_url = getattr(settings, 'MEDIA_URL', '/media/')
            return f"{media_url}{relative_path.replace(os.sep, '/')}"

    # 检查是否在 FILE_PATHS 目录中
    file_path_obj = Path(file_path_str)
    for key, base_path in settings.FILE_PATHS.items():
        base_path_obj = Path(base_path)
        try:
            # 检查文件路径是否在基础路径下
            if file_path_obj.is_relative_to(base_path_obj):
                relative_path = file_path_obj.relative_to(base_path_obj)
                # 返回文件服务URL，对路径进行URL编码
                path_str = str(relative_path).replace(os.sep, '/')
                # 对路径的每一部分进行编码，但保留斜杠
                encoded_parts = '/'.join(quote(part, safe='') for part in path_str.split('/'))
                return f"/api/ai/files/{key}/{encoded_parts}"
        except (ValueError, AttributeError):
            # Python < 3.9 不支持 is_relative_to，使用另一种方法
            try:
                file_path_obj.resolve().relative_to(base_path_obj.resolve())
                relative_path = file_path_obj.relative_to(base_path_obj)
                # 返回文件服务URL，对路径进行URL编码
                path_str = str(relative_path).replace(os.sep, '/')
                # 对路径的每一部分进行编码，但保留斜杠
                encoded_parts = '/'.join(quote(part, safe='') for part in path_str.split('/'))
                return f"/api/ai/files/{key}/{encoded_parts}"
            except (ValueError, AttributeError):
                continue

    # 如果都不匹配，返回原始路径（可能会失败，但至少不会报错）
    return file_path_str


@extend_schema(
    tags=['AI功能'],
    summary='普通版AI提取',
    description='使用AI提取图片中的元素，支持生成1/2张图片，积分消耗根据生成数量而定',
    request={
        'multipart/form-data': {
            'type': 'object',
            'properties': {
                'image_file': {
                    'type': 'string',
                    'format': 'binary',
                    'description': '要处理的图片文件'
                },
                'prompt': {
                    'type': 'string',
                    'description': '提示词（可选）'
                },
                'count': {
                    'type': 'integer',
                    'description': '生成数量，只能是1或2',
                    'enum': [1, 2],
                    'default': 1
                }
            },
            'required': ['image_file']
        }
    },
    responses={
        200: {
            'description': '处理成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '处理完成',
                    'data': {
                        'output_path': '/path/to/output.png',
                        'backup_path': '/path/to/backup.png',
                        'logs': []
                    }
                }
            }
        },
        400: {'description': '处理失败，参数错误或积分不足'}
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def extract_basic(request):
    """
    普通版AI提取
    POST /api/ai/extract-basic/
    """
    user = request.user
    image_file = request.FILES.get('image_file')
    template_name = request.data.get('template_name', '')
    custom_prompt = request.data.get('prompt', '')  # 用户自定义提示词（优先级最高）
    ratio_option = request.data.get('ratio_option', '')  # 比例选项（可选）
    count = int(request.data.get('count', 1))

    # 根据模板名称或自定义提示词获取最终提示词
    prompt = get_prompt(
        'extract_basic',
        template_name=template_name if template_name else None,
        custom_prompt=custom_prompt,
        ratio_option=ratio_option if ratio_option else None
    )

    log_info(
        logger,
        '普通版AI提取',
        'Prompt',
        '生成最终提示词',
        prompt=prompt,
        resolution='默认',
        ratio=ratio_option or '默认'
    )
    # 验证生成数量
    if count not in [1, 2]:
        return Response({
            'success': False,
            'message': '生成数量只能是1或2'
        }, status=status.HTTP_400_BAD_REQUEST)

    if not image_file:
        return Response({
            'success': False,
            'message': '请上传图片'
        }, status=status.HTTP_400_BAD_REQUEST)
    # 检查并扣除积分（根据生成数量）
    cost = settings.SCORE_COSTS['EXTRACT'][count]
    after_score, error_response = _deduct_score_or_error(
        user,
        cost=cost,
        feature='EXTRACT',
        extra={'count': count, 'task_type': 'EXTRACT_BASIC'},
    )
    if error_response is not None:
        return error_response

    # 保存上传文件
    file_path = _save_uploaded_image(
        image_file=image_file,
        base_dir=Path(settings.FILE_PATHS['uploads_extract']),
        username=user.username,
        prefix='用户ID',
        use_username_subdir=False,
    )

    # 创建任务记录（积分已扣除）
    ai_task = AITask.objects.create(
        user=user,
        task_type=AITask.TASK_TYPE_EXTRACT_BASIC,
        status=AITask.STATUS_PENDING,
        image_path=str(file_path),
        prompt=prompt,
        count=count,
        task_no=1,
        cost=cost,
        score_deducted=True  # 标记积分已扣除
    )

    # 异步执行任务
    process_extract_basic_task.delay(ai_task.id)

    # 立即返回任务ID和更新后的积分
    return Response({
        'success': True,
        'message': '任务已创建，正在处理中',
        'data': {
            'task_id': ai_task.id,
            'status': ai_task.status,
            'task_type': ai_task.get_task_type_display(),
            'remaining_score': after_score  # 返回扣除后的积分余额
        }
    }, status=status.HTTP_202_ACCEPTED)


@extend_schema(
    tags=['AI功能'],
    summary='进阶版AI提取',
    description='使用进阶版AI提取图片中的元素，支持生成1/2/4张图片，积分消耗根据生成数量而定',
    request={
        'multipart/form-data': {
            'type': 'object',
            'properties': {
                'image_file': {
                    'type': 'string',
                    'format': 'binary',
                    'description': '要处理的图片文件'
                },
                'prompt': {
                    'type': 'string',
                    'description': '提示词（可选）'
                },
                'count': {
                    'type': 'integer',
                    'description': '生成数量，只能是1、2或4',
                    'enum': [1, 2, 4],
                    'default': 1
                }
            },
            'required': ['image_file']
        }
    },
    responses={
        200: {
            'description': '处理成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '处理完成',
                    'data': {
                        'output_paths': ['/path/to/output1.png', '/path/to/output2.png'],
                        'backup_path': '/path/to/backup.png',
                        'logs': []
                    }
                }
            }
        },
        400: {'description': '处理失败，参数错误或积分不足'}
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def extract_premium(request):
    """
    进阶版AI提取
    POST /api/ai/extract-premium/
    """
    user = request.user
    image_file = request.FILES.get('image_file')
    template_name = request.data.get('template_name', '')
    custom_prompt = request.data.get('prompt', '')  # 用户自定义提示词（优先级最高）
    ratio_option = request.data.get('ratio_option', '')  # 比例选项（可选）
    count = int(request.data.get('count', 1))

    # 当生成数量为4时，接收4个提示词及其对应的模板和比例
    prompts = []
    prompt_templates = []  # 存储每个提示词对应的模板名称
    prompt_ratio_options = []  # 存储每个提示词对应的比例选项
    if count == 4:
        # 接收4个提示词
        prompt1 = request.data.get('prompt1', '').strip()
        prompt2 = request.data.get('prompt2', '').strip()
        prompt3 = request.data.get('prompt3', '').strip()
        prompt4 = request.data.get('prompt4', '').strip()
        prompts = [prompt1, prompt2, prompt3, prompt4]

        # 接收4个模板名称
        template1 = request.data.get('template_name1', '').strip()
        template2 = request.data.get('template_name2', '').strip()
        template3 = request.data.get('template_name3', '').strip()
        template4 = request.data.get('template_name4', '').strip()
        prompt_templates = [template1, template2, template3, template4]

        # 接收4个比例选项
        ratio1 = request.data.get('ratio_option1', '').strip()
        ratio2 = request.data.get('ratio_option2', '').strip()
        ratio3 = request.data.get('ratio_option3', '').strip()
        ratio4 = request.data.get('ratio_option4', '').strip()
        prompt_ratio_options = [ratio1, ratio2, ratio3, ratio4]

        # 检查是否所有提示词和模板都为空（使用默认提示词的情况）
        has_any_prompt = any(prompts)
        # 检查是否选择了默认模板（"默认描述词（还原度极高）"）
        is_default_template = template_name in ['默认描述词（还原度极高）', '默认描述词通用（还原度极高）', '']
        # 检查是否所有模板都是默认模板或为空
        all_default_templates = all(
            t in ['默认描述词（还原度极高）', '默认描述词通用（还原度极高）', ''] or not t
            for t in prompt_templates
        )
        has_any_custom_template = (template_name and not is_default_template) or any(
            t and t not in ['默认描述词（还原度极高）', '默认描述词通用（还原度极高）', '']
            for t in prompt_templates
        )

        log_info(
            logger,
            '进阶版AI提取',
            'Prompt',
            '多提示词参数分析',
            has_any_prompt=has_any_prompt,
            template_name=template_name,
            is_default_template=is_default_template,
            all_default_templates=all_default_templates,
            has_any_custom_template=has_any_custom_template
        )

        # 如果所有提示词都为空，且（没有选择模板 或 只选择了默认模板），使用4个通用提示词
        if not has_any_prompt and (not has_any_custom_template):
            # 从数据库读取通用提示词（包括不可见的模板）
            try:
                templates_dict = {}
                for name in ["进阶版和进阶版Pro通用提示词1", "进阶版和进阶版Pro通用提示词2", 
                            "进阶版和进阶版Pro通用提示词3", "进阶版和进阶版Pro通用提示词4"]:
                        template = PromptTemplate.objects.get(
                            template_type='extract_premium',
                            name=name,
                            is_active=True
                        )
                        templates_dict[name] = template.prompt
                
                default_prompts = [
                    templates_dict.get("进阶版和进阶版Pro通用提示词1", ""),
                    templates_dict.get("进阶版和进阶版Pro通用提示词2", ""),
                    templates_dict.get("进阶版和进阶版Pro通用提示词3", ""),
                    templates_dict.get("进阶版和进阶版Pro通用提示词4", "")
                ]
            except Exception as e:
                logger.error(f"读取通用提示词失败: {str(e)}")
                default_prompts = ["", "", "", ""]
            
            # 如果模板中存在这4个通用提示词，使用它们
            if all(default_prompts):
                prompts = default_prompts
                log_info(
                    logger,
                    '进阶版AI提取',
                    'Prompt',
                    '使用4个默认通用提示词（进阶版和进阶版Pro通用提示词1-4）'
                )
            else:
                # 否则使用默认提示词4次
                default_prompt = get_prompt(
                    'extract_premium',
                    template_name=None,
                    custom_prompt='',
                    ratio_option=None
                )
                prompts = [default_prompt] * 4
                log_warning(
                    logger,
                    '进阶版AI提取',
                    'Prompt',
                    '4个通用提示词模板未找到，使用默认提示词4次'
                )
        else:
            # 为每个提示词生成最终提示词（使用对应的模板和比例）
            final_prompts = []
            for i in range(4):
                current_prompt = prompts[i] if i < len(prompts) else ''
                current_template = prompt_templates[i] if i < len(prompt_templates) else ''
                current_ratio = prompt_ratio_options[i] if i < len(prompt_ratio_options) else ''

                # 如果提示词为空，使用模板生成提示词
                if not current_prompt:
                    if current_template:
                        # 使用指定的模板
                        final_prompt = get_prompt('extract_premium', template_name=current_template, custom_prompt='',
                                                  ratio_option=current_ratio if current_ratio else None)
                    elif template_name:
                        # 使用全局模板
                        final_prompt = get_prompt('extract_premium', template_name=template_name, custom_prompt='',
                                                  ratio_option=current_ratio if current_ratio else ratio_option if ratio_option else None)
                    else:
                        # 使用默认提示词
                        final_prompt = get_prompt('extract_premium', template_name=None, custom_prompt='',
                                                  ratio_option=current_ratio if current_ratio else ratio_option if ratio_option else None)
                else:
                    # 使用用户输入的提示词
                    final_prompt = current_prompt

                final_prompts.append(final_prompt)

            prompts = final_prompts

        log_info(
            logger,
            '进阶版AI提取',
            'Prompt',
            '生成4个最终提示词',
            previews=[p[:50] + '...' if len(p) > 50 else p for p in prompts]
        )
        # 使用第一个提示词作为主提示词（用于存储）
        prompt = prompts[0]
    else:
        # 根据模板名称或自定义提示词获取最终提示词
        prompt = get_prompt(
            'extract_premium',
            template_name=template_name if template_name else None,
            custom_prompt=custom_prompt,
            ratio_option=ratio_option if ratio_option else None
        )
    ratio_info = ratio_option or ''
    if count == 4 and prompt_ratio_options:
        ratio_info = ','.join(r or '默认' for r in prompt_ratio_options if r) or ratio_info
    log_info(
        logger,
        '进阶版AI提取',
        '请求',
        '准备执行',
        prompt=prompt,
        resolution='默认',
        ratio=ratio_info or '默认'
    )
    if count not in [1, 2, 4]:
        return Response({
            'success': False,
            'message': '生成数量只能是1、2或4'
        }, status=status.HTTP_400_BAD_REQUEST)

    if not image_file:
        return Response({
            'success': False,
            'message': '请上传图片'
        }, status=status.HTTP_400_BAD_REQUEST)
    # 检查并扣除积分
    cost = settings.SCORE_COSTS['PREMIUM_EXTRACT'][count]
    after_score, error_response = _deduct_score_or_error(
        user,
        cost=cost,
        feature='PREMIUM_EXTRACT',
        extra={'count': count, 'task_type': 'EXTRACT_PREMIUM'},
    )
    if error_response is not None:
        return error_response

    # 保存上传文件
    file_path = _save_uploaded_image(
        image_file=image_file,
        base_dir=Path(settings.FILE_PATHS['uploads_premium']),
        username=user.username,
        prefix='用户ID',
        use_username_subdir=False,
    )

    # 创建任务记录（积分已扣除）
    extra_params = {}
    if count == 4 and prompts:
        extra_params['prompts'] = prompts  # 存储4个提示词
        if prompt_templates:
            extra_params['prompt_templates'] = prompt_templates  # 存储4个模板名称
        if prompt_ratio_options:
            extra_params['prompt_ratio_options'] = prompt_ratio_options  # 存储4个比例选项

    ai_task = AITask.objects.create(
        user=user,
        task_type=AITask.TASK_TYPE_EXTRACT_PREMIUM,
        status=AITask.STATUS_PENDING,
        image_path=str(file_path),
        prompt=prompt,
        count=count,
        task_no=1,
        cost=cost,
        score_deducted=True,  # 标记积分已扣除
        extra_params=extra_params  # 使用空字典而不是None
    )

    # 异步执行任务
    process_extract_premium_task.delay(ai_task.id)

    # 立即返回任务ID和更新后的积分
    return Response({
        'success': True,
        'message': '任务已创建，正在处理中',
        'data': {
            'task_id': ai_task.id,
            'status': ai_task.status,
            'task_type': ai_task.get_task_type_display(),
            'remaining_score': after_score  # 返回扣除后的积分余额
        }
    }, status=status.HTTP_202_ACCEPTED)


@extend_schema(
    tags=['AI功能'],
    summary='增强版AI提取',
    description='使用增强版AI提取图片中的元素，使用工作流处理，消耗较高积分',
    request={
        'multipart/form-data': {
            'type': 'object',
            'properties': {
                'image_file': {
                    'type': 'string',
                    'format': 'binary',
                    'description': '要处理的图片文件'
                },
                'prompt': {
                    'type': 'string',
                    'description': '提示词（可选）'
                }
            },
            'required': ['image_file']
        }
    },
    responses={
        200: {
            'description': '处理成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '处理完成',
                    'data': {
                        'output_path': '/path/to/output.png',
                        'backup_path': '/path/to/backup.png',
                        'logs': []
                    }
                }
            }
        },
        400: {'description': '处理失败，参数错误或积分不足'}
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def extract_enhanced(request):
    """
    增强版AI提取
    POST /api/ai/extract-enhanced/
    """
    user = request.user
    image_file = request.FILES.get('image_file')
    template_name = request.data.get('template_name', '')
    custom_prompt = request.data.get('prompt', '')  # 用户自定义提示词（优先级最高）
    ratio_option = request.data.get('ratio_option', '')  # 比例选项（可选）

    # 根据模板名称或自定义提示词获取最终提示词
    prompt = get_prompt(
        'extract_enhanced',
        template_name=template_name if template_name else None,
        custom_prompt=custom_prompt,
        ratio_option=ratio_option if ratio_option else None
    )
    log_info(
        logger,
        '增强版AI提取',
        '请求',
        '准备执行',
        prompt=prompt,
        resolution='默认',
        ratio=ratio_option or '默认'
    )
    if not image_file:
        return Response({
            'success': False,
            'message': '请上传图片'
        }, status=status.HTTP_400_BAD_REQUEST)
    # 检查并扣除积分
    cost = settings.SCORE_COSTS['WORKFLOW_EXTRACT']
    after_score, error_response = _deduct_score_or_error(
        user,
        cost=cost,
        feature='WORKFLOW_EXTRACT',
        extra={'task_type': 'EXTRACT_ENHANCED'},
    )
    if error_response is not None:
        return error_response

    # 保存上传文件
    file_path = _save_uploaded_image(
        image_file=image_file,
        base_dir=Path(settings.FILE_PATHS['uploads_enhanced']),
        username=user.username,
        prefix=None,
        use_username_subdir=True,
    )

    # 创建任务记录（积分已扣除）
    ai_task = AITask.objects.create(
        user=user,
        task_type=AITask.TASK_TYPE_EXTRACT_ENHANCED,
        status=AITask.STATUS_QUEUED,
        image_path=str(file_path),
        prompt=prompt,
        task_no=1,
        cost=cost,
        score_deducted=True  # 标记积分已扣除
    )

    queue_snapshot = enqueue_or_start_task(ai_task).to_dict()

    # 立即返回任务ID和更新后的积分
    return Response({
        'success': True,
        'message': '任务已创建，正在处理中',
        'data': {
            'task_id': ai_task.id,
            'status': ai_task.status,
            'task_type': ai_task.get_task_type_display(),
            'remaining_score': after_score,  # 返回扣除后的积分余额
            **queue_snapshot,
        }
    }, status=status.HTTP_202_ACCEPTED)


@extend_schema(
    tags=['AI功能'],
    summary='AI接回位',
    description='使用AI进行图片无缝拼接处理，将图片边缘进行智能接回',
    request={
        'multipart/form-data': {
            'type': 'object',
            'properties': {
                'image_file': {
                    'type': 'string',
                    'format': 'binary',
                    'description': '要处理的图片文件'
                },
                'prompt': {
                    'type': 'string',
                    'description': '提示词（可选）'
                }
            },
            'required': ['image_file']
        }
    },
    responses={
        200: {
            'description': '处理成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '处理完成',
                    'data': {
                        'output_path': '/path/to/output.png',
                        'backup_path': '/path/to/backup.png',
                        'logs': []
                    }
                }
            }
        },
        400: {'description': '处理失败，参数错误或积分不足'}
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def seamless(request):
    """
    AI接回位
    POST /api/ai/seamless/
    """
    user = request.user
    image_file = request.FILES.get('image_file')
    template_name = request.data.get('template_name', '')
    custom_prompt = request.data.get('prompt', '')  # 用户自定义提示词（优先级最高）
    ratio_option = request.data.get('ratio_option', '')  # 比例选项（可选）

    # 根据模板名称或自定义提示词获取最终提示词
    prompt = get_prompt(
        'seamless',
        template_name=template_name if template_name else None,
        custom_prompt=custom_prompt,
        ratio_option=ratio_option if ratio_option else None
    )
    log_info(
        logger,
        'AI接回位',
        '请求',
        '准备执行',
        prompt=prompt,
        resolution='默认',
        ratio=ratio_option or '默认'
    )

    if not image_file:
        return Response({
            'success': False,
            'message': '请上传图片'
        }, status=status.HTTP_400_BAD_REQUEST)
    # 检查并扣除积分
    cost = settings.SCORE_COSTS['WORKFLOW_SEAMLESS']
    allow_zero = settings.SECURITY_CONFIG.get('ALLOW_ZERO_COST_DEDUCTION', False)
    after_score, error_response = _deduct_score_or_error(
        user,
        cost=cost,
        feature='WORKFLOW_SEAMLESS',
        extra={'task_type': 'SEAMLESS'},
        allow_zero=allow_zero,
    )
    if error_response is not None:
        return error_response

    # 保存上传文件
    file_path = _save_uploaded_image(
        image_file=image_file,
        base_dir=Path(settings.FILE_PATHS['uploads_seamless']),
        username=user.username,
        prefix=None,
        use_username_subdir=True,
    )

    # 创建任务记录（积分已扣除）
    ai_task = AITask.objects.create(
        user=user,
        task_type=AITask.TASK_TYPE_SEAMLESS,
        status=AITask.STATUS_QUEUED,
        image_path=str(file_path),
        prompt=prompt,
        task_no=1,
        cost=cost,
        score_deducted=True  # 标记积分已扣除
    )

    queue_snapshot = enqueue_or_start_task(ai_task).to_dict()

    # 立即返回任务ID和更新后的积分
    return Response({
        'success': True,
        'message': '任务已创建，正在处理中',
        'data': {
            'task_id': ai_task.id,
            'status': ai_task.status,
            'task_type': ai_task.get_task_type_display(),
            'remaining_score': after_score,  # 返回扣除后的积分余额
            **queue_snapshot,
        }
    }, status=status.HTTP_202_ACCEPTED)


@extend_schema(
    tags=['AI功能'],
    summary='AI矢量化',
    description='将图片转换为矢量图格式（SVG等），适合用于图标、插画等场景',
    request={
        'multipart/form-data': {
            'type': 'object',
            'properties': {
                'image_file': {
                    'type': 'string',
                    'format': 'binary',
                    'description': '要处理的图片文件'
                },
                'fmt': {
                    'type': 'string',
                    'description': '输出格式，支持 eps/svg',
                    'enum': ['eps', 'svg'],
                    'default': 'eps'
                }
            },
            'required': ['image_file']
        }
    },
    responses={
        200: {
            'description': '处理成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '处理完成',
                    'data': {
                        'output_path': '/path/to/output.svg'
                    }
                }
            }
        },
        400: {'description': '处理失败，参数错误或积分不足'}
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def vectorize(request):
    """
    AI矢量化
    POST /api/ai/vectorize/
    """
    user = request.user
    image_file = request.FILES.get('image_file')
    fmt = request.data.get('fmt') or request.data.get('format') or 'eps'
    fmt = fmt.lower() if isinstance(fmt, str) else 'eps'
    if fmt not in ('eps', 'svg'):
        fmt = 'eps'

    log_info(
        logger,
        'AI矢量化',
        '请求',
        '准备执行',
        prompt=f'输出格式：{fmt}',
        resolution='矢量输出',
        ratio='N/A'
    )

    if not image_file:
        return Response({
            'success': False,
            'message': '请上传图片'
        }, status=status.HTTP_400_BAD_REQUEST)
    # 检查并扣除积分
    cost = settings.SCORE_COSTS['VECTORIZE']
    after_score, error_response = _deduct_score_or_error(
        user,
        cost=cost,
        feature='VECTORIZE',
        extra={'task_type': 'VECTORIZE', 'format': fmt},
    )
    if error_response is not None:
        return error_response

    # 保存上传文件
    file_path = _save_uploaded_image(
        image_file=image_file,
        base_dir=Path(settings.FILE_PATHS['uploads_vectorize']),
        username=user.username,
        prefix='用户ID',
        use_username_subdir=False,
    )

    # 创建任务记录（积分已扣除）
    ai_task = AITask.objects.create(
        user=user,
        task_type=AITask.TASK_TYPE_VECTORIZE,
        status=AITask.STATUS_QUEUED,
        image_path=str(file_path),
        prompt=fmt,
        task_no=1,
        cost=cost,
        score_deducted=True  # 标记积分已扣除
    )

    queue_snapshot = enqueue_or_start_task(ai_task).to_dict()

    # 立即返回任务ID和更新后的积分
    return Response({
        'success': True,
        'message': '任务已创建，正在处理中',
        'data': {
            'task_id': ai_task.id,
            'status': ai_task.status,
            'task_type': ai_task.get_task_type_display(),
            'format': fmt,
            'remaining_score': after_score,  # 返回扣除后的积分余额
            **queue_snapshot,
        }
    }, status=status.HTTP_202_ACCEPTED)


@extend_schema(
    tags=['AI功能'],
    summary='AI重绘',
    description='使用AI对图片进行重绘处理，支持多种参数配置',
    request={
        'multipart/form-data': {
            'type': 'object',
            'properties': {
                'image_file': {
                    'type': 'string',
                    'format': 'binary',
                    'description': '要处理的图片文件'
                },
                'prompt': {
                    'type': 'string',
                    'description': '提示词（可选）'
                }
            },
            'required': ['image_file']
        }
    },
    responses={
        200: {
            'description': '处理成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '处理完成',
                    'data': {
                        'output_path': '/path/to/output.png'
                    }
                }
            }
        },
        400: {'description': '处理失败，参数错误或积分不足'}
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def repaint(request):
    """
    AI重绘
    POST /api/ai/repaint/
    """
    user = request.user

    # 记录请求信息（用于调试）
    log_info(
        logger,
        'AI重绘',
        '请求',
        '收到请求',
        username=user.username,
        content_type=request.content_type,
        files=list(request.FILES.keys()),
        form_keys=list(request.POST.keys())
    )

    image_file = request.FILES.get('image_file')
    params = request.data

    # 详细检查文件上传情况
    if not image_file:
        # 记录详细的调试信息
        log_warning(
            logger,
            'AI重绘',
            '校验',
            '未上传图片文件',
            username=user.username,
            files=dict(request.FILES),
            form=dict(request.POST),
            content_type=request.content_type,
            content_length=request.META.get('CONTENT_LENGTH', 'N/A')
        )

        return Response({
            'success': False,
            'message': '请上传图片文件'
        }, status=status.HTTP_400_BAD_REQUEST)

    # 验证文件大小和类型
    if hasattr(image_file, 'size') and image_file.size == 0:
        log_warning(
            logger,
            'AI重绘',
            '校验',
            '文件大小为0',
            username=user.username,
            filename=image_file.name
        )
        return Response({
            'success': False,
            'message': '上传的文件为空，请重新选择图片'
        }, status=status.HTTP_400_BAD_REQUEST)

    log_info(
        logger,
        'AI重绘',
        '上传',
        '文件上传成功',
        username=user.username,
        filename=image_file.name,
        size=getattr(image_file, 'size', 'N/A')
    )

    # 检查并扣除积分
    cost = settings.SCORE_COSTS['REPAINT']
    log_info(
        logger,
        'AI重绘',
        '积分',
        '开始扣除积分',
        username=user.username,
        cost=cost
    )
    after_score, error_response = _deduct_score_or_error(
        user,
        cost=cost,
        feature='REPAINT',
        extra={'task_type': 'REPAINT'},
    )
    if error_response is not None:
        # 通过 error_response 返回给前端的同时，补一条失败日志
        log_warning(
            logger,
            'AI重绘',
            '积分',
            '积分扣除失败',
            username=user.username,
            # error_response 中已包含友好 message，这里主要记录原始原因
        )
        return error_response

    log_info(
        logger,
        'AI重绘',
        '积分',
        '积分扣除成功',
        username=user.username,
        cost=cost,
        remaining_score=after_score
    )

    # 保存上传文件到本地（作为备份）
    local_file_path = _save_uploaded_image(
        image_file=image_file,
        base_dir=Path(settings.FILE_PATHS['repaint']),
        username=user.username,
        prefix='用户ID',
        use_username_subdir=False,
    )

    # 始终使用本地文件路径保存到 image_path
    # SupirClient 会智能处理：如果路径是本地文件，会自动上传；如果路径不存在，会假设是 Gradio 服务器路径
    file_path = str(local_file_path)

    # 可选：提前上传文件到 Gradio 服务器
    # 之前这里是“最佳努力”，失败时仍继续创建任务，让异步任务再尝试一次。
    # 实际线上如果 Gradio 网关 502，会导致用户长时间等待，因此现在改为“失败即终止任务并退回积分”。
    try:
        service_cfg = settings.AI_SERVICES.get('repaint', {})
        base_url = service_cfg.get('url', 'https://a1.zifeiyuai.top:2345')

        log_info(
            logger,
            'AI重绘',
            'Gradio上传',
            '开始上传文件',
            local_path=str(local_file_path),
            base_url=base_url
        )
        gradio_file_path = _upload_file_to_gradio(local_file_path, base_url)
        log_info(
            logger,
            'AI重绘',
            'Gradio上传',
            '上传成功',
            gradio_path=gradio_file_path
        )
    except Exception as e:
        log_error(
            logger,
            'AI重绘',
            'Gradio上传',
            '上传失败，将终止任务并退回积分',
            error=str(e)
        )
        # 退回积分
        try:
            refund_success, after_refund = ScoreManager.add_score(
                username=user.username,
                amount=cost,
                feature='REFUND',
                extra={'task_type': 'REPAINT', 'reason': 'Gradio 上传失败'}
            )
            if not refund_success:
                log_error(
                    logger,
                    'AI重绘',
                    '积分',
                    '上传失败时退回积分失败',
                    username=user.username,
                    amount=cost
                )
            else:
                log_info(
                    logger,
                    'AI重绘',
                    '积分',
                    '上传失败，已退回积分',
                    username=user.username,
                    amount=cost,
                    remaining_score=after_refund
                )
        except Exception as refund_err:
            log_error(
                logger,
                'AI重绘',
                '积分',
                '上传失败时退回积分异常',
                error=str(refund_err)
            )
        return Response({
            'success': False,
            'message': 'AI 重绘服务当前不可用，请稍后重试（上传失败）'
        }, status=status.HTTP_502_BAD_GATEWAY)

    # 解析配置参数
    import json
    config_json = params.get('config', '{}')
    try:
        config_params = json.loads(config_json) if isinstance(config_json, str) else config_json
    except (json.JSONDecodeError, TypeError):
        config_params = {}

    # 提取参数（优先使用 config 中的参数，否则使用直接传递的参数）
    prompt = config_params.get('prompt', params.get('prompt', ''))
    a_prompt = config_params.get('a_prompt', params.get('a_prompt', ''))
    n_prompt = config_params.get('n_prompt', params.get('n_prompt', ''))

    # 将所有参数保存到 prompt 字段（作为 JSON 字符串）
    # 包含所有前端可能传递的参数
    repaint_params = {
        'username': user.username,  # 用户名
        'prompt': prompt,
        'a_prompt': a_prompt,
        'n_prompt': n_prompt,
        'num_samples': config_params.get('num_samples', 1),
        'upscale': config_params.get('upscale', 2),
        'edm_steps': config_params.get('edm_steps', 45),
        's_stage1': config_params.get('s_stage1', -1.0),
        's_stage2': config_params.get('s_stage2', 1.0),
        's_cfg': config_params.get('s_cfg', 4.0),
        'seed': config_params.get('seed', -1),
        'random_seed': config_params.get('random_seed', config_params.get('seed', -1) == -1),
        's_churn': config_params.get('s_churn', 5),
        's_noise': config_params.get('s_noise', 1.003),
        'color_fix_type': config_params.get('color_fix_type', 'Wavelet'),
        'diff_dtype': config_params.get('diff_dtype', 'fp16'),
        'ae_dtype': config_params.get('ae_dtype', 'bf16'),
        'gamma': config_params.get('gamma', 1.0),
        'linear_cfg': config_params.get('linear_cfg', True),
        'linear_s_stage2': config_params.get('linear_s_stage2', False),
        'cfg_start': config_params.get('cfg_start', 3.0),
        'stage2_start': config_params.get('stage2_start', 0.0),
        'model_select': config_params.get('model_select', 'v0-Q'),
        # 新增参数（完整 API）
        'style': config_params.get('style', '通用风格'),
        'model': config_params.get('model', config_params.get('model_variant', '2.相似度重绘模型_v4.0.safetensors')),
        'model_variant': config_params.get('model_variant', '2.相似度重绘模型_v4.0.safetensors'),
        'main_prompt': config_params.get('main_prompt', config_params.get('job_note', '')),
        'job_note': config_params.get('job_note', ''),
        'qs': config_params.get('qs', ''),
        'face_prompt': config_params.get('face_prompt', config_params.get('image_hint', '')),
        'image_hint': config_params.get('image_hint', ''),
        'face_resolution': config_params.get('face_resolution', 1024),
        'sampler': config_params.get('sampler', 'DPMPP2M'),
        'save_captions': config_params.get('save_captions', True),
        'apply_bg': config_params.get('apply_bg', False),
        'apply_face': config_params.get('apply_face', False),
        # 前端传递的是 enable_prompt_enhancer，需要映射到 apply_llava
        'apply_llava': config_params.get('apply_llava', config_params.get('enable_prompt_enhancer', False)),
        # 前端传递的是 enable_image_prompt，需要映射到 apply_ultra
        'apply_ultra': config_params.get('apply_ultra', config_params.get('apply_supir',
                                                                          config_params.get('enable_image_prompt',
                                                                                            True))),
        'auto_unload_llava': config_params.get('auto_unload_llava', False),
        'batch_process_folder': config_params.get('batch_process_folder', ''),
        'temperature': config_params.get('temperature', 0.2),
        'top_p': config_params.get('top_p', 0.7),
        'num_images': config_params.get('num_images', 1),
        'llava_question': config_params.get('llava_question',
                                            'Describe this image and its style in a very detailed manner. The image is a realistic photography, not an art painting.'),
        'fn_index': config_params.get('fn_index', 11),
        'trigger_id': config_params.get('trigger_id', 56),
        'use_sync': config_params.get('use_sync', True),
    }

    # 将参数保存为 JSON 字符串到 prompt 字段
    prompt_json = json.dumps(repaint_params, ensure_ascii=False)
    resolution_value = config_params.get('resolution') or config_params.get('face_resolution')
    ratio_value = config_params.get('aspect_ratio') or config_params.get('ratio_option')
    log_info(
        logger,
        'AI重绘',
        '请求',
        '准备执行',
        prompt=prompt or repaint_params.get('prompt'),
        resolution=str(resolution_value) if resolution_value else '默认',
        ratio=ratio_value or '默认'
    )
    # 创建任务记录（积分已扣除）
    ai_task = AITask.objects.create(
        user=user,
        task_type=AITask.TASK_TYPE_REPAINT,
        status=AITask.STATUS_PENDING,
        image_path=str(file_path),
        prompt=prompt_json,  # 保存完整参数 JSON
        task_no=1,
        cost=cost,
        score_deducted=True  # 标记积分已扣除
    )

    # 使用队列系统：根据当前并发情况决定立即执行还是排队
    queue_snapshot = enqueue_or_start_task(ai_task)

    # 获取队列信息用于返回给前端
    queue_info = get_queue_snapshot_for_task(ai_task)

    # 立即返回任务ID、更新后的积分和队列信息
    return Response({
        'success': True,
        'message': '任务已创建，正在处理中' if not queue_info.get('in_queue') else '任务已加入排队',
        'data': {
            'task_id': ai_task.id,
            'status': ai_task.status,
            'task_type': ai_task.get_task_type_display(),
            'remaining_score': after_score,  # 返回扣除后的积分余额
            # 队列信息
            'in_queue': queue_info.get('in_queue', False),
            'queue_position': queue_info.get('queue_position', 0),
            'queue_size': queue_info.get('queue_size', 0),
            'active_slots': queue_info.get('active_slots', 0),
            'max_slots': queue_info.get('max_slots', 1),
        }
    }, status=status.HTTP_202_ACCEPTED)


@extend_schema(
    tags=['AI功能'],
    summary='获取提示词模板列表',
    description='获取指定类型的提示词模板列表，前端用于显示模板选项',
    parameters=[
        {
            'name': 'type',
            'in': 'query',
            'required': True,
            'schema': {'type': 'string', 'enum': ['extract_basic', 'extract_premium', 'extract_enhanced', 'extract_advanced', 'extract_comprehensive', 'seamless']},
            'description': '模板类型'
        }
    ],
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'template_type': 'extract_basic',
                        'template_names': ['默认描述词（还原度极高）', '偏矢量风格']
                    }
                }
            }
        },
        400: {'description': '参数错误'}
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_prompt_templates(request):
    """
    获取提示词模板列表
    GET /api/ai/prompt-templates/?type=extract_basic
    """
    from .models import PromptTemplate
    
    template_type = request.query_params.get('type', '')

    if not template_type:
        return Response({
            'success': False,
            'message': '请指定模板类型 (type)'
        }, status=status.HTTP_400_BAD_REQUEST)

    valid_types = ['extract_basic', 'extract_premium', 'extract_enhanced', 'extract_advanced', 'extract_comprehensive', 'seamless']
    if template_type not in valid_types:
        return Response({
            'success': False,
            'message': f'无效的模板类型，必须是以下之一: {", ".join(valid_types)}'
        }, status=status.HTTP_400_BAD_REQUEST)

    try:
        # 从数据库获取启用的、前端可见的模板，按order和name排序
        templates = PromptTemplate.objects.filter(
            template_type=template_type,
            is_active=True,
            is_visible_to_frontend=True  # 只返回前端可见的模板
        ).order_by('order', 'name')
        
        template_names = [t.name for t in templates]
        
        return Response({
            'success': True,
            'message': '获取成功',
            'data': {
                'template_type': template_type,
                'template_names': template_names
            }
        })
    except Exception as e:
        return Response({
            'success': False,
            'message': f'获取模板列表失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    tags=['AI功能'],
    summary='查询任务状态',
    description='根据任务ID查询任务处理状态和结果',
    responses={
        200: {
            'description': '查询成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'task_id': 1,
                        'status': 'processing',
                        'task_type': '普通版AI提取',
                        'output_path': '/api/ai/files/extract/xxx.png',
                        'logs': ['开始处理...']
                    }
                }
            }
        },
        404: {'description': '任务不存在'}
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_task_status(request, task_id):
    """
    查询任务状态
    GET /api/ai/tasks/{task_id}/
    """
    try:
        ai_task = AITask.objects.get(id=task_id, user=request.user)
    except AITask.DoesNotExist:
        return Response({
            'success': False,
            'message': '任务不存在'
        }, status=status.HTTP_404_NOT_FOUND)

    # 防御性处理：如果任务长时间处于处理中/等待状态，自动标记为失败，避免前端一直显示“处理中”
    try:
        if ai_task.status in (AITask.STATUS_PENDING, AITask.STATUS_PROCESSING):
            # 允许的最长处理时间（秒），默认 20 分钟，可通过配置覆盖
            max_duration = int(getattr(settings, 'AI_TASK_MAX_PROCESSING_SECONDS', 20 * 60))
            started_at = ai_task.started_at or ai_task.created_at
            if started_at and (timezone.now() - started_at).total_seconds() > max_duration:
                ai_task.status = AITask.STATUS_FAILED
                if not ai_task.error_message:
                    ai_task.error_message = '任务超时或异常终止，请重试'
                if not ai_task.completed_at:
                    ai_task.completed_at = timezone.now()
                ai_task.save(update_fields=['status', 'error_message', 'completed_at'])
    except Exception as timeout_err:
        log_warning(
            logger,
            '任务查询',
            '超时检查',
            '检查任务超时时发生异常',
            error=str(timeout_err)
        )

    # 如果任务仍在排队，尝试唤醒队列，防止调度卡住
    if ai_task.status == AITask.STATUS_QUEUED:
        try:
            dispatch_queued_tasks()
        except Exception as dispatch_err:
            log_warning(
                logger,
                '任务查询',
                '队列',
                '调度排队任务失败（查询接口触发）',
                error=str(dispatch_err)
            )
        else:
            # 刷新任务状态，确保返回最新的排队/处理中状态
            ai_task.refresh_from_db()

    # 构建响应数据
    data = {
        'task_id': ai_task.id,
        'status': ai_task.status,
        'status_display': ai_task.get_status_display(),
        'task_type': ai_task.get_task_type_display(),
        'created_at': ai_task.created_at.isoformat(),
        'logs': ai_task.logs or [],
    }
    data.update(get_queue_snapshot_for_task(ai_task))

    # 添加原图路径和备份路径（所有状态都返回，用于前端恢复显示）
    if ai_task.image_path:
        data['image_path'] = _convert_path_to_url(ai_task.image_path)
    if ai_task.backup_path:
        data['backup_path'] = _convert_path_to_url(ai_task.backup_path)

    # 如果任务已开始，添加开始时间
    if ai_task.started_at:
        data['started_at'] = ai_task.started_at.isoformat()

    # 如果任务已完成，添加结果
    if ai_task.status == AITask.STATUS_COMPLETED:
        data['completed_at'] = ai_task.completed_at.isoformat() if ai_task.completed_at else None
        data['duration'] = ai_task.duration
        data['output_path'] = _convert_path_to_url(ai_task.output_path) if ai_task.output_path else None
        if ai_task.output_paths:
            data['output_paths'] = [
                _convert_path_to_url(path) for path in ai_task.output_paths
            ]
        if ai_task.output_paths:
            data['output_paths'] = [
                _convert_path_to_url(path) for path in ai_task.output_paths
            ]
        # 从 logs 中提取生成的提示词
        if ai_task.logs:
            for log in ai_task.logs:
                if isinstance(log, str) and '[GENERATED_PROMPT]' in log:
                    match = re.search(r'\[GENERATED_PROMPT\](.*?)\[/GENERATED_PROMPT\]', log)
                    if match:
                        data['generated_prompt'] = match.group(1)
                        break

    # 如果任务失败，添加错误信息
    if ai_task.status == AITask.STATUS_FAILED:
        data['error_message'] = ai_task.error_message
        data['completed_at'] = ai_task.completed_at.isoformat() if ai_task.completed_at else None

    return Response({
        'success': True,
        'message': '查询成功',
        'data': data
    })


@extend_schema(
    tags=['AI功能'],
    summary='删除任务',
    description='根据任务ID删除任务记录',
    responses={
        200: {
            'description': '删除成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '任务已删除'
                }
            }
        },
        404: {'description': '任务不存在'}
    }
)
@extend_schema(
    tags=['AI功能'],
    summary='取消任务',
    description='取消正在排队或处理中的任务',
    responses={
        200: {
            'description': '取消成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '任务已取消'
                }
            }
        },
        400: {'description': '任务无法取消'},
        404: {'description': '任务不存在'}
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_task(request, task_id):
    """
    取消任务
    POST /api/ai/tasks/{task_id}/cancel/
    """
    try:
        # 用户只能取消自己的任务，管理员可以取消任何任务
        if request.user.is_staff:
            ai_task = AITask.objects.get(id=task_id)
        else:
            ai_task = AITask.objects.get(id=task_id, user=request.user)
    except AITask.DoesNotExist:
        return Response({
            'success': False,
            'message': '任务不存在'
        }, status=status.HTTP_404_NOT_FOUND)

    # 只能取消排队中、等待处理或处理中的任务
    if ai_task.status not in (AITask.STATUS_QUEUED, AITask.STATUS_PENDING, AITask.STATUS_PROCESSING):
        return Response({
            'success': False,
            'message': f'任务状态为 {ai_task.get_status_display()}，无法取消'
        }, status=status.HTTP_400_BAD_REQUEST)

    # 更新任务状态为已取消
    ai_task.status = AITask.STATUS_CANCELLED
    ai_task.completed_at = timezone.now()
    ai_task.error_message = '任务已被用户取消'
    ai_task.save(update_fields=['status', 'completed_at', 'error_message'])

    # 如果任务正在处理中，尝试终止 Celery 任务
    if ai_task.celery_task_id:
        try:
            from celery import current_app
            # 先尝试强制终止（terminate=True）
            # 注意：thread/solo 并发模式不支持强制终止，会抛出 NotImplementedError
            current_app.control.revoke(ai_task.celery_task_id, terminate=True)
            log_info(
                logger,
                '任务取消',
                'Celery',
                '已终止 Celery 任务',
                celery_task_id=ai_task.celery_task_id
            )
        except NotImplementedError:
            # thread/solo 模式不支持强制终止，降级为仅取消（不强制终止）
            # 任务会继续运行直到自然结束，但状态已标记为已取消
            try:
                from celery import current_app
                current_app.control.revoke(ai_task.celery_task_id, terminate=False)
                log_info(
                    logger,
                    '任务取消',
                    'Celery',
                    '已取消 Celery 任务（thread/solo 模式不支持强制终止）',
                    celery_task_id=ai_task.celery_task_id
                )
            except Exception as fallback_err:
                log_warning(
                    logger,
                    '任务取消',
                    'Celery',
                    '取消 Celery 任务失败',
                    error=str(fallback_err)
                )
        except Exception as e:
            log_warning(
                logger,
                '任务取消',
                'Celery',
                '终止 Celery 任务失败',
                error=str(e)
            )

    # 退回积分
    if ai_task.score_deducted and ai_task.cost > 0:
        try:
            from apps.scores.models import ScoreManager
            refund_success, after_refund = ScoreManager.add_score(
                username=ai_task.user.username,
                amount=ai_task.cost,
                feature='REFUND',
                extra={'task_id': ai_task.id, 'reason': '任务取消'}
            )
            if refund_success:
                log_info(
                    logger,
                    '任务取消',
                    '积分',
                    '任务取消，已退回积分',
                    task_id=task_id,
                    amount=ai_task.cost,
                    remaining_score=after_refund
                )
            else:
                log_warning(
                    logger,
                    '任务取消',
                    '积分',
                    '任务取消，退回积分失败',
                    task_id=task_id,
                    amount=ai_task.cost
                )
        except Exception as refund_err:
            log_error(
                logger,
                '任务取消',
                '积分',
                '任务取消时退回积分失败',
                error=str(refund_err)
            )

    # 尝试唤醒队列中的其他任务
    try:
        from .concurrency import dispatch_queued_tasks
        dispatch_queued_tasks()
    except Exception as dispatch_err:
        log_warning(
            logger,
            '任务取消',
            '队列',
            '调度排队任务失败',
            error=str(dispatch_err)
        )

    return Response({
        'success': True,
        'message': '任务已取消'
    })


@extend_schema(
    tags=['AI功能'],
    summary='管理员任务列表',
    description='管理员查看所有任务列表',
    responses={
        200: {
            'description': '查询成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'tasks': [],
                        'total': 0
                    }
                }
            }
        },
        403: {'description': '无权限'}
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_task_list(request):
    """
    管理员任务列表
    GET /api/ai/admin/tasks/
    """
    if not request.user.is_staff:
        return Response({
            'success': False,
            'message': '无权限访问'
        }, status=status.HTTP_403_FORBIDDEN)

    from django.core.paginator import Paginator

    # 获取查询参数
    page = int(request.query_params.get('page', 1))
    page_size = int(request.query_params.get('page_size', 20))
    task_type = request.query_params.get('task_type', None)
    task_status = request.query_params.get('status', None)  # 使用task_status避免与rest_framework.status冲突
    username = request.query_params.get('username', None)
    search = request.query_params.get('search', None)

    # 构建查询
    queryset = AITask.objects.all().select_related('user').order_by('-created_at')

    if task_type:
        queryset = queryset.filter(task_type=task_type)
    if task_status:
        queryset = queryset.filter(status=task_status)
    if username:
        queryset = queryset.filter(user__username__icontains=username)
    if search:
        queryset = queryset.filter(
            Q(id__icontains=search) |
            Q(user__username__icontains=search) |
            Q(error_message__icontains=search)
        )

    # 分页
    paginator = Paginator(queryset, page_size)
    page_obj = paginator.get_page(page)

    # 序列化任务数据
    tasks = []
    for task in page_obj:
        task_data = {
            'id': task.id,
            'task_type': task.task_type,
            'task_type_display': task.get_task_type_display(),
            'status': task.status,
            'status_display': task.get_status_display(),
            'user': {
                'id': task.user.username if task.user else None,  # User模型使用username作为主键
                'username': task.user.username if task.user else None,
            } if task.user else None,
            'cost': task.cost,
            'created_at': task.created_at.isoformat(),
            'started_at': task.started_at.isoformat() if task.started_at else None,
            'completed_at': task.completed_at.isoformat() if task.completed_at else None,
            'error_message': task.error_message,
            'output_path': _convert_path_to_url(task.output_path) if task.output_path else None,
        }
        tasks.append(task_data)

    return Response({
        'success': True,
        'message': '查询成功',
        'data': {
            'tasks': tasks,
            'total': paginator.count,
            'page': page,
            'page_size': page_size,
            'total_pages': paginator.num_pages
        }
    })


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_task(request, task_id):
    """
    删除任务
    DELETE /api/ai/tasks/{task_id}/delete/
    """
    try:
        # 用户只能删除自己的任务，管理员可以删除任何任务
        if request.user.is_staff:
            ai_task = AITask.objects.get(id=task_id)
        else:
            ai_task = AITask.objects.get(id=task_id, user=request.user)

        # 支持多模态提取（综合版）单条结果删除：
        # 如果带了 path 参数，并且是综合版任务，则只从 output_paths 中移除对应路径
        path = request.query_params.get('path') if hasattr(request, 'query_params') else request.GET.get('path')
        if path and ai_task.task_type == AITask.TASK_TYPE_EXTRACT_COMPREHENSIVE and ai_task.output_paths:
            original_paths = list(ai_task.output_paths or [])
            # 过滤掉匹配的路径（可能出现多次，统一移除）
            remaining_paths = [p for p in original_paths if p != path]

            if remaining_paths:
                ai_task.output_paths = remaining_paths
                # 如果主输出正好是被删的这一张，顺便切换到剩余第一张
                if ai_task.output_path == path:
                    ai_task.output_path = remaining_paths[0]
                ai_task.save(update_fields=['output_paths', 'output_path'])
                return Response({
                    'success': True,
                    'message': '结果已删除'
                })
            else:
                # 如果删掉后没有任何结果了，就删除整个任务
                ai_task.delete()
                return Response({
                    'success': True,
                    'message': '任务已删除'
                })

        # 默认逻辑：删除整个任务
        ai_task.delete()
        return Response({
            'success': True,
            'message': '任务已删除'
        })
    except AITask.DoesNotExist:
        return Response({
            'success': False,
            'message': '任务不存在'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([AllowAny])  # 允许匿名访问，图片需要公开访问
@cache_control(max_age=3600)
def serve_file(request, file_type, file_path):
    """
    提供文件访问服务
    GET /api/ai/files/<file_type>/<file_path>
    file_type: FILE_PATHS 中的键（如 'extract', 'premium' 等）
    file_path: 相对于基础路径的文件路径
    """
    import logging
    logger = logging.getLogger(__name__)

    # 检查文件类型是否有效
    if file_type not in settings.FILE_PATHS:
        raise Http404("文件类型不存在")

    # 构建完整文件路径
    base_path = Path(settings.FILE_PATHS[file_type])

    # Django 的 path:file_path 应该已经自动解码了URL编码
    # 但为了安全起见，我们再次解码（多次解码是安全的）
    file_path_decoded = unquote(unquote(file_path))  # 双重解码，以防万一

    # 规范化路径，防止路径遍历攻击
    try:
        # 将路径转换为 Path 对象，处理 Windows 路径分隔符
        file_path_normalized = file_path_decoded.replace('\\', '/')
        full_path = (base_path / file_path_normalized).resolve()
    except Exception as e:
        log_warning(
            logger,
            '文件服务',
            '路径解析',
            '路径解析失败',
            raw_path=file_path,
            decoded_path=file_path_decoded,
            error=str(e)
        )
        raise Http404("文件路径无效")

    # 安全检查：确保文件在基础路径下
    base_path_resolved = base_path.resolve()
    try:
        full_path.relative_to(base_path_resolved)
    except ValueError:
        log_warning(
            logger,
            '文件服务',
            '安全检查',
            '路径安全检查失败',
            full_path=str(full_path),
            base_path=str(base_path_resolved)
        )
        raise Http404("文件不存在")

    # 检查文件是否存在
    if not full_path.exists() or not full_path.is_file():
        log_warning(
            logger,
            '文件服务',
            '文件检查',
            '文件不存在',
            full_path=str(full_path)
        )
        raise Http404("文件不存在")

    # 根据文件扩展名设置内容类型
    content_type = 'application/octet-stream'
    suffix = full_path.suffix.lower()
    mime_types = {
        '.png': 'image/png',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.gif': 'image/gif',
        '.webp': 'image/webp',
        '.svg': 'image/svg+xml',
        '.eps': 'application/postscript',
        '.pdf': 'application/pdf',
    }
    content_type = mime_types.get(suffix, 'application/octet-stream')

    # 返回文件（使用同步方式，避免异步警告）
    file_handle = open(full_path, 'rb')
    response = FileResponse(file_handle, content_type=content_type)
    # 设置文件下载名称（可选）
    response['Content-Disposition'] = f'inline; filename="{full_path.name}"'
    return response


@extend_schema(
    tags=['AI功能'],
    summary='进阶版Pro AI提取',
    description='使用Gemini原生格式进行进阶版AI提取，支持分辨率指定（1K/2K/4K）和宽高比选择',
    request={
        'multipart/form-data': {
            'type': 'object',
            'properties': {
                'image_file': {
                    'type': 'string',
                    'format': 'binary',
                    'description': '要处理的图片文件'
                },
                'prompt': {
                    'type': 'string',
                    'description': '提示词（可选）'
                },
                'template_name': {
                    'type': 'string',
                    'description': '模板名称（可选）'
                },
                'ratio_option': {
                    'type': 'string',
                    'description': '比例选项（可选）'
                },
                'aspect_ratio': {
                    'type': 'string',
                    'description': '宽高比',
                    'enum': ['1:1', '16:9', '9:16', '4:3', '3:4', '3:2', '2:3', '21:9', '5:4', '4:5'],
                    'default': '1:1'
                },
                'resolution': {
                    'type': 'string',
                    'description': '分辨率',
                    'enum': ['1K', '2K', '4K'],
                    'default': '2K'
                },
                'count': {
                    'type': 'integer',
                    'description': '生成数量，只能是1、2或4',
                    'enum': [1, 2, 4],
                    'default': 1
                }
            },
            'required': ['image_file']
        }
    },
    responses={
        200: {
            'description': '处理成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '任务已创建，正在处理中',
                    'data': {
                        'task_id': 123,
                        'status': 'pending',
                        'task_type': 'AI进阶版Pro提取',
                        'remaining_score': 95
                    }
                }
            }
        },
        400: {'description': '处理失败，参数错误或积分不足'}
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def extract_advanced(request):
    """
    进阶版Pro AI提取 - 使用Gemini原生格式
    POST /api/ai/extract-advanced/
    """
    try:
        user = request.user
        image_file = request.FILES.get('image_file')
        template_name = request.data.get('template_name', '')
        custom_prompt = request.data.get('prompt', '')  # 用户自定义提示词（优先级最高）
        ratio_option = request.data.get('ratio_option', '')  # 比例选项（可选）
        aspect_ratio = request.data.get('aspect_ratio', '1:1')  # 宽高比
        resolution = request.data.get('resolution', '2K')  # 分辨率

        # 安全解析 count 参数
        try:
            count = int(request.data.get('count', 1))
        except (ValueError, TypeError) as e:
            log_warning(
                logger,
                '进阶版Pro AI提取',
                '参数',
                'count 参数解析失败，使用默认值 1',
                raw_value=request.data.get('count'),
                error=str(e)
            )
            count = 1  # 默认值

        # 验证参数
        valid_aspect_ratios = ['1:1', '16:9', '9:16', '4:3', '3:4', '3:2', '2:3', '21:9', '5:4', '4:5']
        valid_resolutions = ['1K', '2K', '4K']
        valid_counts = [1, 2, 4]

        if aspect_ratio not in valid_aspect_ratios:
            return Response({
                'success': False,
                'message': f'无效的宽高比，支持: {", ".join(valid_aspect_ratios)}'
            }, status=status.HTTP_400_BAD_REQUEST)

        if resolution not in valid_resolutions:
            return Response({
                'success': False,
                'message': f'无效的分辨率，支持: {", ".join(valid_resolutions)}'
            }, status=status.HTTP_400_BAD_REQUEST)

        if count not in valid_counts:
            return Response({
                'success': False,
                'message': f'生成数量只能是: {", ".join(map(str, valid_counts))}'
            }, status=status.HTTP_400_BAD_REQUEST)

        if not image_file:
            return Response({
                'success': False,
                'message': '请上传图片'
            }, status=status.HTTP_400_BAD_REQUEST)

        # 当生成数量为4时，接收4个提示词及其对应的模板和比例
        prompts = []
        prompt_templates = []  # 存储每个提示词对应的模板名称
        prompt_ratio_options = []  # 存储每个提示词对应的比例选项
        if count == 4:
            # 接收4个提示词
            prompt1 = request.data.get('prompt1', '').strip()
            prompt2 = request.data.get('prompt2', '').strip()
            prompt3 = request.data.get('prompt3', '').strip()
            prompt4 = request.data.get('prompt4', '').strip()
            prompts = [prompt1, prompt2, prompt3, prompt4]

            # 接收4个模板名称
            template1 = request.data.get('template_name1', '').strip()
            template2 = request.data.get('template_name2', '').strip()
            template3 = request.data.get('template_name3', '').strip()
            template4 = request.data.get('template_name4', '').strip()
            prompt_templates = [template1, template2, template3, template4]

            # 接收4个比例选项
            ratio1 = request.data.get('ratio_option1', '').strip()
            ratio2 = request.data.get('ratio_option2', '').strip()
            ratio3 = request.data.get('ratio_option3', '').strip()
            ratio4 = request.data.get('ratio_option4', '').strip()
            prompt_ratio_options = [ratio1, ratio2, ratio3, ratio4]

            # 检查是否所有提示词和模板都为空（使用默认提示词的情况）
            has_any_prompt = any(prompts)
            # 检查是否选择了默认模板（"默认描述词（还原度极高）"）
            is_default_template = template_name in ['默认描述词（还原度极高）', '默认描述词通用（还原度极高）', '']
            # 检查是否所有模板都是默认模板或为空
            all_default_templates = all(
                t in ['默认描述词（还原度极高）', '默认描述词通用（还原度极高）', ''] or not t
                for t in prompt_templates
            )
            has_any_custom_template = (template_name and not is_default_template) or any(
                t and t not in ['默认描述词（还原度极高）', '默认描述词通用（还原度极高）', '']
                for t in prompt_templates
            )

            log_info(
                logger,
                '进阶版Pro AI提取',
                'Prompt',
                '多提示词参数分析',
                has_any_prompt=has_any_prompt,
                template_name=template_name,
                is_default_template=is_default_template,
                all_default_templates=all_default_templates,
                has_any_custom_template=has_any_custom_template
            )

            # 如果所有提示词都为空，且（没有选择模板 或 只选择了默认模板），使用4个通用提示词
            if not has_any_prompt and (not has_any_custom_template):
                # 从数据库读取通用提示词（包括不可见的模板）
                try:
                    templates_dict = {}
                    for name in ["进阶版和进阶版Pro通用提示词1", "进阶版和进阶版Pro通用提示词2", 
                                "进阶版和进阶版Pro通用提示词3", "进阶版和进阶版Pro通用提示词4"]:
                            template = PromptTemplate.objects.get(
                                template_type='extract_advanced',
                                name=name,
                                is_active=True
                            )
                            templates_dict[name] = template.prompt
                    
                    default_prompts = [
                        templates_dict.get("进阶版和进阶版Pro通用提示词1", ""),
                        templates_dict.get("进阶版和进阶版Pro通用提示词2", ""),
                        templates_dict.get("进阶版和进阶版Pro通用提示词3", ""),
                        templates_dict.get("进阶版和进阶版Pro通用提示词4", "")
                    ]
                except Exception as e:
                    logger.error(f"读取通用提示词失败: {str(e)}")
                    default_prompts = ["", "", "", ""]
                
                # 如果模板中存在这4个通用提示词，使用它们
                if all(default_prompts):
                    prompts = default_prompts
                    log_info(
                        logger,
                        '进阶版Pro AI提取',
                        'Prompt',
                        '使用4个默认通用提示词（进阶版和进阶版Pro通用提示词1-4）'
                    )
                else:
                    # 否则使用默认提示词4次
                    default_prompt = get_prompt(
                        'extract_advanced',
                        template_name=None,
                        custom_prompt='',
                        ratio_option=None
                    )
                    prompts = [default_prompt] * 4
                    log_warning(
                        logger,
                        '进阶版Pro AI提取',
                        'Prompt',
                        '4个通用提示词模板未找到，使用默认提示词4次'
                    )
            else:
                # 为每个提示词生成最终提示词（使用对应的模板和比例）
                final_prompts = []
                for i in range(4):
                    current_prompt = prompts[i] if i < len(prompts) else ''
                    current_template = prompt_templates[i] if i < len(prompt_templates) else ''
                    current_ratio = prompt_ratio_options[i] if i < len(prompt_ratio_options) else ''

                    # 如果提示词为空，使用模板生成提示词
                    if not current_prompt:
                        if current_template:
                            # 使用指定的模板
                            final_prompt = get_prompt('extract_advanced', template_name=current_template,
                                                      custom_prompt='',
                                                      ratio_option=current_ratio if current_ratio else None)
                        elif template_name:
                            # 使用全局模板
                            final_prompt = get_prompt('extract_advanced', template_name=template_name, custom_prompt='',
                                                      ratio_option=current_ratio if current_ratio else ratio_option if ratio_option else None)
                        else:
                            # 使用默认提示词
                            final_prompt = get_prompt('extract_advanced', template_name=None, custom_prompt='',
                                                      ratio_option=current_ratio if current_ratio else ratio_option if ratio_option else None)
                    else:
                        # 使用用户输入的提示词
                        final_prompt = current_prompt

                    final_prompts.append(final_prompt)

                prompts = final_prompts

            log_info(
                logger,
                '进阶版Pro AI提取',
                'Prompt',
                '生成4个最终提示词',
                previews=[p[:50] + '...' if len(p) > 50 else p for p in prompts]
            )
            # 使用第一个提示词作为主提示词（用于存储）
            prompt = prompts[0]
        else:
            # 根据模板名称或自定义提示词获取最终提示词
            prompt = get_prompt(
                'extract_advanced',
                template_name=template_name if template_name else None,
                custom_prompt=custom_prompt,
                ratio_option=ratio_option if ratio_option else None
            )
        ratio_info = aspect_ratio
        if count == 4 and prompt_ratio_options:
            ratio_info = ','.join(r or aspect_ratio for r in prompt_ratio_options if r) or aspect_ratio
        log_info(
            logger,
            '进阶版Pro AI提取',
            '请求',
            '准备执行',
            prompt=prompt,
            resolution=resolution,
            ratio=ratio_info or '默认'
        )

        # 检查并扣除积分 - 进阶Pro按分辨率和数量区分积分
        # 1K / 2K 分辨率：1张 7积分，2张 12积分，4张 20积分
        # 4K 分辨率：1张 10积分，2张 18积分，4张 30积分
        if resolution == '4K':
            advanced_4k_costs = {
                1: 10,
                2: 18,
                4: 30,
            }
            cost = advanced_4k_costs.get(count, 10)
        else:
            # 非 4K（1K / 2K）仍可从配置读取，默认 7/12/20
            cost_config = settings.SCORE_COSTS.get('ADVANCED_EXTRACT', {})
            if isinstance(cost_config, dict):
                # 如果配置里没有，则使用约定的默认值
                default_costs = {1: 7, 2: 12, 4: 20}
                cost = cost_config.get(count, default_costs.get(count, cost_config.get(1, 7)))
            else:
                # 旧配置或者单值配置，退回到 7 积分基准
                base = cost_config or 7
                # 根据数量近似扩展
                if count == 1:
                    cost = base
                elif count == 2:
                    cost = 12
                elif count == 4:
                    cost = 20
                else:
                    cost = base

        after_score, error_response = _deduct_score_or_error(
            user,
            cost=cost,
            feature='ADVANCED_EXTRACT',
            extra={
                'count': count,
                'resolution': resolution,
                'aspect_ratio': aspect_ratio,
                'task_type': 'EXTRACT_ADVANCED',
            },
        )
        if error_response is not None:
            return error_response

        # 保存上传文件
        file_path = _save_uploaded_image(
            image_file=image_file,
            base_dir=Path(settings.FILE_PATHS.get(
                'uploads_extract_advanced',
                settings.FILE_PATHS.get('uploads_premium', 'uploads/premium')
            )),
            username=user.username,
            prefix='进阶版Pro提取',
            use_username_subdir=False,
        )

        # 创建任务记录（积分已扣除）
        extra_params = {
            'aspect_ratio': aspect_ratio,
            'resolution': resolution,
            'template_name': template_name,
            'ratio_option': ratio_option
        }
        if count == 4 and prompts:
            extra_params['prompts'] = prompts  # 存储4个提示词
            if prompt_templates:
                extra_params['prompt_templates'] = prompt_templates  # 存储4个模板名称
            if prompt_ratio_options:
                extra_params['prompt_ratio_options'] = prompt_ratio_options  # 存储4个比例选项

        ai_task = AITask.objects.create(
            user=user,
            task_type='EXTRACT_ADVANCED',  # 新的任务类型
            status=AITask.STATUS_PENDING,
            image_path=str(file_path),
            prompt=prompt,
            count=count,
            task_no=1,
            cost=cost,
            score_deducted=True,  # 标记积分已扣除
            extra_params=extra_params
        )

        # 异步执行任务
        from .tasks_advanced import process_extract_advanced_task
        process_extract_advanced_task.delay(ai_task.id)

        # 立即返回任务ID和更新后的积分
        return Response({
            'success': True,
            'message': '任务已创建，正在处理中',
            'data': {
                'task_id': ai_task.id,
                'status': ai_task.status,
                'task_type': 'AI进阶版Pro提取',
                'remaining_score': after_score  # 返回扣除后的积分余额
            }
        }, status=status.HTTP_202_ACCEPTED)
    except Exception as e:
        # 捕获所有未处理的异常，记录详细日志并返回友好的错误消息
        log_error(
            logger,
            '进阶版Pro AI提取',
            '异常',
            '未处理的异常',
            error=str(e),
            request_data=request.data,
            request_files=list(request.FILES.keys()) if request.FILES else '无文件'
        )
        return Response({
            'success': False,
            'message': f'请求处理失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    tags=['AI功能'],
    summary='多模态提取AI提取',
    description='多模态提取AI提取，同时使用普通版、进阶版、增强版、进阶版Pro四种方式处理，生成4张图片',
    request={
        'multipart/form-data': {
            'type': 'object',
            'properties': {
                'image_file': {
                    'type': 'string',
                    'format': 'binary',
                    'description': '要处理的图片文件'
                },
                'prompt': {
                    'type': 'string',
                    'description': '提示词（可选，留空使用默认）'
                },
                'ratio_option': {
                    'type': 'string',
                    'description': '比例选项（可选）'
                }
            },
            'required': ['image_file']
        }
    },
    responses={
        200: {
            'description': '处理成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '处理完成',
                    'data': {
                        'task_id': 1,
                        'output_paths': ['/path/to/output1.png', '/path/to/output2.png', '/path/to/output3.png',
                                         '/path/to/output4.png']
                    }
                }
            }
        },
        400: {'description': '处理失败，参数错误或积分不足'}
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def extract_comprehensive(request):
    """
    多模态提取AI提取 - 同时使用四种方式处理
    POST /api/ai/extract-comprehensive/
    """
    try:
        user = request.user
        image_file = request.FILES.get('image_file')
        custom_prompt = request.data.get('prompt', '').strip()
        template_name = request.data.get('template_name', '').strip()  # 支持模板名称
        ratio_option = request.data.get('ratio_option', '')

        if not image_file:
            return Response({
                'success': False,
                'message': '请上传图片'
            }, status=status.HTTP_400_BAD_REQUEST)

        # 检查并扣除积分（固定15积分）
        cost = 15
        after_score, error_response = _deduct_score_or_error(
            user,
            cost=cost,
            feature='MULTI_MODAL_EXTRACT',
            extra={'task_type': 'EXTRACT_COMPREHENSIVE'},
        )
        if error_response is not None:
            return error_response

        # 保存上传文件
        file_path = _save_uploaded_image(
            image_file=image_file,
            base_dir=Path(settings.FILE_PATHS.get(
                'uploads_extract_comprehensive',
                settings.FILE_PATHS.get('uploads_extract', 'uploads/extract')
            )),
            username=user.username,
            prefix='多模态提取提取',
            use_username_subdir=False,
        )

        # 获取四个版本的提示词
        # 优先级：自定义提示词 > 模板名称 > 各版本默认提示词
        if custom_prompt:
            # 使用用户自定义提示词
            prompt_basic = custom_prompt
            prompt_premium = custom_prompt
            prompt_enhanced = custom_prompt
            prompt_advanced = custom_prompt
        elif template_name:
            # 使用模板名称（多模态提取专用模板）
            template_prompt = get_prompt('extract_comprehensive', template_name=template_name, custom_prompt='',
                                       ratio_option=ratio_option if ratio_option else None)
            prompt_basic = template_prompt
            prompt_premium = template_prompt
            prompt_enhanced = template_prompt
            prompt_advanced = template_prompt
        else:
            # 使用各版本的默认提示词
            prompt_basic = get_prompt('extract_basic', template_name=None, custom_prompt='',
                                      ratio_option=ratio_option if ratio_option else None)
            prompt_premium = get_prompt('extract_premium', template_name=None, custom_prompt='',
                                        ratio_option=ratio_option if ratio_option else None)
            prompt_enhanced = get_prompt('extract_enhanced', template_name=None, custom_prompt='',
                                         ratio_option=ratio_option if ratio_option else None)
            prompt_advanced = get_prompt('extract_advanced', template_name=None, custom_prompt='',
                                         ratio_option=ratio_option if ratio_option else None)

        # 日志打印
        log_prompt = custom_prompt or template_name or '使用默认提示词'
        log_info(
            logger,
            '多模态提取AI提取',
            '请求',
            '准备执行',
            prompt=log_prompt,
            resolution='4K',
            ratio=ratio_option or '默认'
        )

        # 创建主任务记录（积分已扣除）
        ai_task = AITask.objects.create(
            user=user,
            task_type=AITask.TASK_TYPE_EXTRACT_COMPREHENSIVE,
            status=AITask.STATUS_PENDING,
            image_path=str(file_path),
            prompt=custom_prompt or template_name or '多模态提取提取（使用各版本默认提示词）',
            count=4,  # 固定生成4张图片
            task_no=1,
            cost=cost,
            score_deducted=True,
            extra_params={
                'prompts': {
                    'basic': prompt_basic,
                    'premium': prompt_premium,
                    'enhanced': prompt_enhanced,
                    'advanced': prompt_advanced
                },
                'ratio_option': ratio_option
            }
        )

        # 异步执行任务
        from .tasks import process_extract_comprehensive_task
        process_extract_comprehensive_task.delay(ai_task.id)

        # 立即返回任务ID和更新后的积分
        return Response({
            'success': True,
            'message': '任务已创建，正在处理中',
            'data': {
                'task_id': ai_task.id,
                'status': ai_task.status,
                'task_type': '多模态提取AI提取',
                'remaining_score': after_score
            }
        }, status=status.HTTP_202_ACCEPTED)
    except Exception as e:
        log_error(
            logger,
            '多模态提取AI提取',
            '异常',
            '未处理的异常',
            error=str(e)
        )
        return Response({
            'success': False,
            'message': f'请求处理失败: {str(e)}'
        }, status=status.HTTP_400_BAD_REQUEST)


# 管理员提示词模板管理视图
@extend_schema(
    tags=['管理员'],
    summary='获取提示词模板列表（管理员）',
    description='管理员获取提示词模板列表，包含详细信息',
    parameters=[
        OpenApiParameter('template_type', OpenApiTypes.STR, description='模板类型过滤'),
        OpenApiParameter('is_active', OpenApiTypes.BOOL, description='是否启用过滤'),
    ]
)
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_prompt_template_list(request):
    """
    管理员提示词模板列表（GET）和创建（POST）
    GET /api/ai/admin/prompt-templates/
    POST /api/ai/admin/prompt-templates/
    """
    if request.method == 'GET':
        queryset = PromptTemplate.objects.select_related('created_by').all()
        
        # 过滤
        template_type = request.query_params.get('template_type')
        if template_type:
            queryset = queryset.filter(template_type=template_type)
        
        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        queryset = queryset.order_by('template_type', 'order', 'name')
        serializer = PromptTemplateSerializer(queryset, many=True)
        
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    elif request.method == 'POST':
        serializer = PromptTemplateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response({
                'success': True,
                'message': '创建成功',
                'data': serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response({
            'success': False,
            'message': '创建失败',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    tags=['管理员'],
    summary='提示词模板详情（管理员）',
    description='获取、更新或删除提示词模板'
)
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_prompt_template_detail(request, pk):
    """
    管理员提示词模板详情操作
    GET /api/ai/admin/prompt-templates/<pk>/
    PUT /api/ai/admin/prompt-templates/<pk>/
    PATCH /api/ai/admin/prompt-templates/<pk>/
    DELETE /api/ai/admin/prompt-templates/<pk>/
    """
    try:
        template = PromptTemplate.objects.get(pk=pk)
    except PromptTemplate.DoesNotExist:
        return Response({
            'success': False,
            'message': '模板不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = PromptTemplateSerializer(template)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    elif request.method == 'PUT':
        serializer = PromptTemplateSerializer(template, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': '更新成功',
                'data': serializer.data
            })
        return Response({
            'success': False,
            'message': '更新失败',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'PATCH':
        serializer = PromptTemplateSerializer(template, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': '更新成功',
                'data': serializer.data
            })
        return Response({
            'success': False,
            'message': '更新失败',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        template.delete()
        return Response({
            'success': True,
            'message': '删除成功'
        }, status=status.HTTP_204_NO_CONTENT)
