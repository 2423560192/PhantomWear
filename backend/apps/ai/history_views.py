"""
AI功能历史记录视图
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema
from apps.scores.models import ScoreAudit
from apps.ai.models import AITask
from django.conf import settings
import os
from pathlib import Path
from urllib.parse import quote


def _get_ai_history(user, feature, limit=60):
    """
    从任务记录中获取AI处理历史（包含任务状态）
    """
    # 映射功能类型到任务类型
    feature_to_task_type = {
        'EXTRACT': AITask.TASK_TYPE_EXTRACT_BASIC,
        'PREMIUM_EXTRACT': AITask.TASK_TYPE_EXTRACT_PREMIUM,
        'WORKFLOW_EXTRACT': AITask.TASK_TYPE_EXTRACT_ENHANCED,
        'ADVANCED_EXTRACT': AITask.TASK_TYPE_EXTRACT_ADVANCED,
        'COMPREHENSIVE_EXTRACT': AITask.TASK_TYPE_EXTRACT_COMPREHENSIVE,
        'WORKFLOW_SEAMLESS': AITask.TASK_TYPE_SEAMLESS,
        'VECTORIZE': AITask.TASK_TYPE_VECTORIZE,
        'REPAINT': AITask.TASK_TYPE_REPAINT,
    }
    
    task_type = feature_to_task_type.get(feature)
    if not task_type:
        # 如果找不到对应的任务类型，回退到从积分审计记录获取
        return _get_ai_history_from_score_audit(user, feature, limit)
    
    # 从任务表获取历史记录
    tasks = AITask.objects.filter(
        user=user,
        task_type=task_type
    )

    # 非综合版：排除综合版的子任务（这些子任务在 extra_params 中带有 parent_task_id）
    # 避免综合版的结果出现在普通版 / 进阶版等各自的历史里
    if task_type != AITask.TASK_TYPE_EXTRACT_COMPREHENSIVE:
        tasks = tasks.filter(extra_params__parent_task_id__isnull=True)

    tasks = tasks.order_by('-created_at')[:limit]
    
    history_items = []
    for task in tasks:
        # 构建基础信息
        item = {
            'id': task.id,
            'task_id': task.id,
            'status': task.status,
            'status_display': task.get_status_display(),
            'timestamp': task.created_at.isoformat(),
            'created_at': task.created_at.isoformat(),
        }
        
        # 添加原图路径，用于前端对比显示
        if task.image_path:
            item['image_path'] = _convert_path_to_url(task.image_path)
            item['original_image_path'] = task.image_path
        
        # 如果任务已完成，添加输出路径
        if task.status == AITask.STATUS_COMPLETED:
            if task.output_paths:
                # 多个输出路径
                for idx, path in enumerate(task.output_paths):
                    item_copy = item.copy()
                    item_copy['url'] = _convert_path_to_url(path)
                    item_copy['path'] = path
                    # 多模态提取：统一展示为“多模态1/2/3/4”
                    if task.task_type == AITask.TASK_TYPE_EXTRACT_COMPREHENSIVE:
                        item_copy['version_label'] = f'多模态{idx + 1}'
                    history_items.append(item_copy)
            elif task.output_path:
                # 单个输出路径
                item['url'] = _convert_path_to_url(task.output_path)
                item['path'] = task.output_path
                history_items.append(item)
            else:
                # 已完成但没有输出路径，仍然添加到历史记录
                history_items.append(item)
        else:
            # 任务还在处理中或失败，也添加到历史记录（前端可以显示状态）
            if task.output_path:
                item['url'] = _convert_path_to_url(task.output_path)
                item['path'] = task.output_path
            if task.error_message:
                item['error_message'] = task.error_message
            history_items.append(item)
    
    return history_items


def _get_ai_history_from_score_audit(user, feature, limit=60):
    """
    从积分审计记录中获取AI处理历史（兼容旧数据）
    """
    records = ScoreAudit.objects.filter(
        username=user.username,
        feature=feature,
        delta__lt=0  # 只获取扣费记录
    ).order_by('-ts')[:limit]
    
    history_items = []
    for record in records:
        extra = record.extra or {}
        output_path = extra.get('output_path') or extra.get('output_paths')
        
        if output_path:
            if isinstance(output_path, list):
                # 多个输出路径（如进阶版提取）
                for path in output_path:
                    history_items.append({
                        'id': record.id,
                        'url': _convert_path_to_url(path),
                        'timestamp': record.ts.isoformat(),
                        'path': path,
                        'status': 'completed',  # 旧数据默认为已完成
                        'status_display': '已完成'
                    })
            else:
                # 单个输出路径
                history_items.append({
                    'id': record.id,
                    'url': _convert_path_to_url(output_path),
                    'timestamp': record.ts.isoformat(),
                    'path': output_path,
                    'status': 'completed',  # 旧数据默认为已完成
                    'status_display': '已完成'
                })
    
    return history_items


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
        # 确保 media_root 也是字符串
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
    summary='普通版AI提取历史',
    description='获取当前用户的普通版AI提取历史记录',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': [
                        {
                            'id': 1,
                            'url': '/media/output.png',
                            'timestamp': '2024-01-01T12:00:00Z',
                            'path': '/path/to/output.png'
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def extract_basic_history(request):
    """获取普通版AI提取历史"""
    history_items = _get_ai_history(request.user, 'EXTRACT')
    return Response({
        'success': True,
        'data': history_items
    })


@extend_schema(
    tags=['AI功能'],
    summary='进阶版AI提取历史',
    description='获取当前用户的进阶版AI提取历史记录',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': [
                        {
                            'id': 1,
                            'url': '/media/output.png',
                            'timestamp': '2024-01-01T12:00:00Z',
                            'path': '/path/to/output.png'
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def extract_premium_history(request):
    """获取进阶版AI提取历史"""
    history_items = _get_ai_history(request.user, 'PREMIUM_EXTRACT')
    return Response({
        'success': True,
        'data': history_items
    })


@extend_schema(
    tags=['AI功能'],
    summary='进阶版Pro AI提取历史',
    description='获取当前用户的进阶版Pro AI提取历史记录',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': [
                        {
                            'id': 1,
                            'url': '/media/output.png',
                            'timestamp': '2024-01-01T12:00:00Z',
                            'path': '/path/to/output.png'
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def extract_advanced_history(request):
    """获取进阶版Pro AI提取历史"""
    history_items = _get_ai_history(request.user, 'ADVANCED_EXTRACT')
    return Response({
        'success': True,
        'data': history_items
    })


@extend_schema(
    tags=['AI功能'],
    summary='多模态提取AI提取历史',
    description='获取当前用户的多模态提取AI提取历史记录',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': [
                        {
                            'id': 1,
                            'url': '/media/output.png',
                            'timestamp': '2024-01-01T12:00:00Z',
                            'path': '/path/to/output.png'
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def extract_comprehensive_history(request):
    """获取多模态提取AI提取历史"""
    history_items = _get_ai_history(request.user, 'COMPREHENSIVE_EXTRACT')
    return Response({
        'success': True,
        'data': history_items
    })


@extend_schema(
    tags=['AI功能'],
    summary='增强版AI提取历史',
    description='获取当前用户的增强版AI提取历史记录',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': [
                        {
                            'id': 1,
                            'url': '/media/output.png',
                            'timestamp': '2024-01-01T12:00:00Z',
                            'path': '/path/to/output.png'
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def extract_enhanced_history(request):
    """获取增强版AI提取历史"""
    history_items = _get_ai_history(request.user, 'WORKFLOW_EXTRACT')
    return Response({
        'success': True,
        'data': history_items
    })


@extend_schema(
    tags=['AI功能'],
    summary='AI接回位历史',
    description='获取当前用户的AI接回位处理历史记录',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': [
                        {
                            'id': 1,
                            'url': '/media/output.png',
                            'timestamp': '2024-01-01T12:00:00Z',
                            'path': '/path/to/output.png'
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def seamless_history(request):
    """获取AI接回位历史"""
    history_items = _get_ai_history(request.user, 'WORKFLOW_SEAMLESS')
    return Response({
        'success': True,
        'data': history_items
    })


@extend_schema(
    tags=['AI功能'],
    summary='AI矢量化历史',
    description='获取当前用户的AI矢量化处理历史记录',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': [
                        {
                            'id': 1,
                            'url': '/media/output.svg',
                            'timestamp': '2024-01-01T12:00:00Z',
                            'path': '/path/to/output.svg'
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def vectorize_history(request):
    """获取AI矢量化历史"""
    history_items = _get_ai_history(request.user, 'VECTORIZE')
    return Response({
        'success': True,
        'data': history_items
    })


@extend_schema(
    tags=['AI功能'],
    summary='AI重绘历史',
    description='获取当前用户的AI重绘处理历史记录',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': [
                        {
                            'id': 1,
                            'url': '/media/output.png',
                            'timestamp': '2024-01-01T12:00:00Z',
                            'path': '/path/to/output.png'
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def repaint_history(request):
    """获取AI重绘历史"""
    history_items = _get_ai_history(request.user, 'REPAINT')
    return Response({
        'success': True,
        'data': history_items
    })



