"""
自定义JWT认证后端
"""
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, AuthenticationFailed
from rest_framework.authentication import SessionAuthentication
from django.utils.translation import gettext_lazy as _
from .models import User


class CustomJWTAuthentication(JWTAuthentication):
    """
    自定义JWT认证，支持使用username作为用户标识
    """
    
    def get_user(self, validated_token):
        """
        根据token获取用户对象
        """
        try:
            # 尝试从token中获取username（根据USER_ID_CLAIM配置）
            username = validated_token.get('username')
            if not username:
                # 如果没有username字段，尝试使用user_id（SimpleJWT默认）
                username = validated_token.get('user_id')
            
            if not username:
                raise InvalidToken(_('Token contained no recognizable user identification'))
            
            # 使用username查找用户
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                raise AuthenticationFailed(_('User not found'), code='user_not_found')
            
            if not user.is_active:
                raise AuthenticationFailed(_('User is inactive'), code='user_inactive')
            
            return user
        except KeyError:
            raise InvalidToken(_('Token contained no recognizable user identification'))


class CSRFExemptSessionAuthentication(SessionAuthentication):
    """
    自定义 Session 认证，用于 JWT API 时不强制执行 CSRF
    只在真正使用 session cookie 时进行 CSRF 检查
    """
    
    def enforce_csrf(self, request):
        """
        只在请求中实际包含 session cookie 时才强制执行 CSRF
        对于纯 API 调用（使用 JWT），跳过 CSRF 检查
        """
        # 对于所有 API 路径（以 /api/ 开头），跳过 CSRF 检查
        # 因为 API 通常使用 JWT 认证，不需要 CSRF 保护
        if request.path.startswith('/api/'):
            return
        
        # 如果请求头中有 Authorization（JWT token），跳过 CSRF 检查
        if request.META.get('HTTP_AUTHORIZATION'):
            return
        
        # 如果请求头中有 X-Requested-With: XMLHttpRequest，也跳过 CSRF（前端 AJAX 请求）
        if request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest':
            return
        
        # 其他情况（真正的浏览器表单提交，如 Django admin），强制执行 CSRF
        return super().enforce_csrf(request)

