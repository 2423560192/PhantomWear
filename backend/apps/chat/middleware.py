"""
WebSocket JWT认证中间件
"""
from urllib.parse import parse_qs
from channels.middleware import BaseMiddleware
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import InvalidToken

from apps.users.models import User


@database_sync_to_async
def get_user_from_token(token):
    """
    从token获取用户
    """
    try:
        access_token = AccessToken(token)
        username = access_token.get('username') or access_token.get('user_id')
        if username:
            user = User.objects.get(username=username)
            if user.is_active:
                return user
    except (InvalidToken, User.DoesNotExist, KeyError, Exception):
        pass
    return AnonymousUser()


class JWTAuthMiddleware(BaseMiddleware):
    """
    WebSocket JWT认证中间件
    支持从URL查询参数或Cookie中获取token
    """
    
    async def __call__(self, scope, receive, send):
        # 只处理WebSocket连接
        if scope['type'] != 'websocket':
            return await super().__call__(scope, receive, send)
        
        # 从查询参数获取token
        query_string = scope.get('query_string', b'').decode('utf-8')
        query_params = parse_qs(query_string)
        token = query_params.get('token', [None])[0]
        
        # 如果没有token，尝试从headers中获取Cookie
        if not token:
            headers = dict(scope.get('headers', []))
            cookie_header = headers.get(b'cookie', b'').decode('utf-8')
            if cookie_header:
                cookies = {}
                for cookie in cookie_header.split(';'):
                    if '=' in cookie:
                        key, value = cookie.strip().split('=', 1)
                        cookies[key] = value
                token = cookies.get('zfyai_token')
        
        # 如果有token，验证并设置用户
        if token:
            scope['user'] = await get_user_from_token(token)
        else:
            scope['user'] = AnonymousUser()
        
        return await super().__call__(scope, receive, send)


def JWTAuthMiddlewareStack(inner):
    """
    WebSocket JWT认证中间件栈
    """
    return JWTAuthMiddleware(inner)

