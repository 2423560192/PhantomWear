"""
限流中间件
"""
from django.utils.deprecation import MiddlewareMixin
from django.core.cache import cache
from django.http import JsonResponse
from django.conf import settings
import time


class RateLimitMiddleware(MiddlewareMixin):
    """
    限流中间件
    基于Redis实现IP和用户限流
    """
    
    def process_request(self, request):
        """
        处理请求，检查限流
        """
        if not settings.SECURITY_CONFIG.get('RATE_LIMIT_ENABLED', True):
            return None
        
        # 跳过某些路径（包括 WebSocket 连接路径）
        if (request.path.startswith('/admin/') or 
            request.path.startswith('/static/') or 
            request.path.startswith('/ws/')):
            return None
        
        # 获取IP地址
        ip = self.get_client_ip(request)
        
        # 获取用户标识
        user_key = None
        if hasattr(request, 'user') and request.user.is_authenticated:
            user_key = f"user:{request.user.username}"
        
        # 检查IP限流
        if self.is_rate_limited(ip, 'ip'):
            return JsonResponse({
                'success': False,
                'message': '请求过于频繁，请稍后再试'
            }, status=429)
        
        # 检查用户限流
        if user_key and self.is_rate_limited(user_key, 'user'):
            return JsonResponse({
                'success': False,
                'message': '请求过于频繁，请稍后再试'
            }, status=429)
        
        return None
    
    def get_client_ip(self, request):
        """获取客户端IP"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def is_rate_limited(self, key, limit_type='ip'):
        """
        检查是否超过限流
        """
        config = settings.SECURITY_CONFIG
        if limit_type == 'ip':
            limit_per_minute = config.get('RATE_LIMIT_PER_MINUTE', 60)
            limit_per_hour = config.get('RATE_LIMIT_PER_HOUR', 1000)
        else:
            limit_per_minute = config.get('RATE_LIMIT_PER_MINUTE', 60)
            limit_per_hour = config.get('RATE_LIMIT_PER_HOUR', 1000)
        
        # 每分钟限流
        minute_key = f"rate_limit:{key}:minute"
        minute_count = cache.get(minute_key, 0)
        if minute_count >= limit_per_minute:
            return True
        cache.set(minute_key, minute_count + 1, 60)
        
        # 每小时限流
        hour_key = f"rate_limit:{key}:hour"
        hour_count = cache.get(hour_key, 0)
        if hour_count >= limit_per_hour:
            return True
        cache.set(hour_key, hour_count + 1, 3600)
        
        return False

