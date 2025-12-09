"""
自定义异常处理
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    自定义异常处理器
    """
    response = exception_handler(exc, context)
    
    if response is not None:
        custom_response_data = {
            'success': False,
            'message': str(exc),
            'data': None,
        }
        
        # 添加详细错误信息（开发环境）
        if hasattr(exc, 'detail'):
            if isinstance(exc.detail, dict):
                custom_response_data['errors'] = exc.detail
            elif isinstance(exc.detail, list):
                custom_response_data['errors'] = exc.detail
            else:
                custom_response_data['message'] = str(exc.detail)
        
        response.data = custom_response_data
        
        # 记录错误日志
        logger.error(f"API Error: {exc}", exc_info=True)
    else:
        # 处理未捕获的异常
        logger.error(f"Unhandled exception: {exc}", exc_info=True)
        response = Response({
            'success': False,
            'message': '服务器内部错误',
            'data': None,
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return response

