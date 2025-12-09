"""
安全中间件
"""
from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse
from django.core.cache import cache
from django.conf import settings
from utils.helpers import verify_signature, get_timestamp
import json


class SecurityMiddleware(MiddlewareMixin):
    """
    安全中间件
    实现接口签名校验、防重放攻击等
    """
    
    # 白名单路径（不需要签名验证）
    WHITELIST_PATHS = [
        '/api/auth/login/',
        '/api/auth/register/',
        '/api/auth/send-otp/',
        '/api/auth/reset-password/',
        '/api/ads/list/',
        '/api/payments/notify/',  # 支付回调接口（外部调用，不需要签名验证）
    ]
    
    def process_request(self, request):
        """
        处理请求，验证签名
        """
        # 跳过某些路径（包括 WebSocket 连接路径）
        if (request.path.startswith('/admin/') or 
            request.path.startswith('/static/') or 
            request.path.startswith('/ws/')):
            return None
        
        # 检查白名单
        if any(request.path.startswith(path) for path in self.WHITELIST_PATHS):
            return None
        
        # 检查是否需要签名验证
        if not settings.SECURITY_CONFIG.get('SIGNATURE_ENABLED', False):
            return None
        
        # 获取签名相关头部
        signature = request.META.get('HTTP_X_SIGNATURE')
        timestamp = request.META.get('HTTP_X_TIMESTAMP')
        nonce = request.META.get('HTTP_X_NONCE')
        
        if not all([signature, timestamp, nonce]):
            return JsonResponse({
                'success': False,
                'message': '缺少签名参数'
            }, status=403)
        
        # 验证时间戳（防止重放攻击）
        try:
            ts = int(timestamp)
            current_ts = get_timestamp()
            ttl = settings.SECURITY_CONFIG.get('SIGNATURE_TTL', 300)
            if abs(current_ts - ts) > ttl:
                return JsonResponse({
                    'success': False,
                    'message': '请求已过期'
                }, status=403)
        except ValueError:
            return JsonResponse({
                'success': False,
                'message': '时间戳格式错误'
            }, status=403)
        
        # 检查nonce是否已使用（防重放）
        nonce_key = f"nonce:{nonce}"
        if cache.get(nonce_key):
            return JsonResponse({
                'success': False,
                'message': '请求重复'
            }, status=403)
        cache.set(nonce_key, True, ttl)
        
        # 构建签名参数
        params = {
            'timestamp': timestamp,
            'nonce': nonce,
            'method': request.method,
            'path': request.path,
        }
        
        # 添加请求体参数（如果是POST/PUT/PATCH）
        if request.method in ['POST', 'PUT', 'PATCH']:
            try:
                body = json.loads(request.body.decode('utf-8'))
                params.update(body)
            except:
                pass
        
        # 验证签名
        if not verify_signature(params, signature):
            return JsonResponse({
                'success': False,
                'message': '签名验证失败'
            }, status=403)
        
        return None

