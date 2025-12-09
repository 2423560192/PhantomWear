"""
认证中间件
"""
from django.utils.deprecation import MiddlewareMixin
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import InvalidToken
from apps.users.models import User


class AuthMiddleware(MiddlewareMixin):
    """
    认证中间件
    从Cookie中读取token并设置request.user
    """
    
    def process_request(self, request):
        """
        处理请求，从Cookie中获取token并设置用户
        """
        # 跳过某些路径
        if request.path.startswith('/admin/') or request.path.startswith('/static/'):
            return None
        
        # 尝试从Cookie获取token
        token = request.COOKIES.get('zfyai_token')
        if not token:
            return None
        
        try:
            # 验证token
            access_token = AccessToken(token)
            # SimpleJWT默认使用'user_id'作为claim名称，即使设置了USER_ID_CLAIM
            # 但值应该是username（因为USER_ID_FIELD是'username'）
            username = access_token.get('username') or access_token.get('user_id')
            if username:
                user = User.objects.get(username=username)
                request.user = user
        except (InvalidToken, User.DoesNotExist, KeyError):
            # Token无效或用户不存在，清除Cookie
            pass
        
        return None

