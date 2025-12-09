"""
ASGI config for 子非鱼AI平台 project.
"""
import os
from django.conf import settings

from channels.routing import ProtocolTypeRouter, URLRouter
from channels.security.websocket import AllowedHostsOriginValidator
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# 初始化Django
django_asgi_app = get_asgi_application()

from apps.chat import routing
from apps.chat.middleware import JWTAuthMiddlewareStack

# WebSocket 路由配置
websocket_application = JWTAuthMiddlewareStack(
    URLRouter(
        routing.websocket_urlpatterns
    )
)

# 在开发环境中，如果 ALLOWED_HOSTS 包含 '*'，则跳过 origin 验证
# 在生产环境中，应该使用 AllowedHostsOriginValidator
if not (settings.DEBUG and '*' in settings.ALLOWED_HOSTS):
    websocket_application = AllowedHostsOriginValidator(websocket_application)

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": websocket_application,
})

