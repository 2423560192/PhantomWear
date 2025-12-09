"""
聊天WebSocket消费者
"""
import json

from asgiref.sync import sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import AnonymousUser
from django.conf import settings
import redis.asyncio as redis

from .models import ChatRoom, ChatMessage, ChatMute
from .serializers import ChatMessageSerializer
from .utils import mask_forbidden_words
from django.utils import timezone
from django.db.models import Q


def get_redis_client():
    """获取 Redis 客户端"""
    redis_host = getattr(settings, 'REDIS_HOST', 'localhost')
    redis_port = getattr(settings, 'REDIS_PORT', 6379)
    redis_password = getattr(settings, 'REDIS_PASSWORD', None)
    
    if redis_password:
        return redis.Redis(
            host=redis_host,
            port=redis_port,
            password=redis_password,
            decode_responses=True
        )
    else:
        return redis.Redis(
            host=redis_host,
            port=redis_port,
            decode_responses=True
        )


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat_{self.room_id}'
        self.online_count_key = f'chat:online_count:{self.room_id}'

        room_exists = await sync_to_async(ChatRoom.objects.filter(id=self.room_id, is_active=True).exists)()
        if not room_exists:
            await self.close(code=4004)
            return

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()
        
        # 增加在线人数计数器
        await self.increment_online_count()
        
        # 广播在线人数更新
        await self.broadcast_user_count()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)
        
        # 减少在线人数计数器
        await self.decrement_online_count()
        
        # 广播在线人数更新
        await self.broadcast_user_count()
    
    async def increment_online_count(self):
        """增加在线人数"""
        try:
            redis_client = get_redis_client()
            await redis_client.incr(self.online_count_key)
            await redis_client.expire(self.online_count_key, 3600)  # 1小时过期
            await redis_client.aclose()
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f'增加在线人数失败: {e}')
    
    async def decrement_online_count(self):
        """减少在线人数"""
        try:
            redis_client = get_redis_client()
            count = await redis_client.decr(self.online_count_key)
            if count and count <= 0:
                # 如果计数小于等于0，删除key
                await redis_client.delete(self.online_count_key)
            await redis_client.aclose()
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f'减少在线人数失败: {e}')
    
    async def broadcast_user_count(self):
        """广播当前房间的在线人数更新通知"""
        # 发送在线人数更新消息，让前端知道需要重新获取在线人数
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'user_count_update',
            }
        )
    
    async def user_count_update(self, event):
        """处理在线人数更新消息"""
        # 发送一个特殊类型的消息，让前端知道需要更新在线人数
        await self.send(text_data=json.dumps({
            'type': 'user_count_update',
        }))

    async def receive(self, text_data=None, bytes_data=None):
        if not text_data:
            return

        user = self.scope.get('user', AnonymousUser())
        # 检查用户是否已认证（对于同步用户对象）
        is_authenticated = getattr(user, 'is_authenticated', False) if not isinstance(user, AnonymousUser) else False
        if isinstance(user, AnonymousUser) or not is_authenticated:
            await self.send(
                text_data=json.dumps(
                    {
                        'type': 'error',
                        'message': '需要登录后才能发送消息',
                    }
                )
            )
            return

        data = json.loads(text_data)
        content = data.get('content')
        message_type = data.get('message_type', ChatMessage.TYPE_TEXT)
        metadata = data.get('metadata') or {}

        if not content or not content.strip():
            await self.send(
                text_data=json.dumps(
                    {
                        'type': 'error',
                        'message': '消息内容不能为空',
                    }
                )
            )
            return

        sanitized_content, violations = await sync_to_async(mask_forbidden_words)(content.strip())
        if violations:
            await self.send(
                text_data=json.dumps(
                    {
                        'type': 'warning',
                        'message': '消息包含违禁词，已自动替换',
                        'forbidden_words': violations,
                    }
                )
            )

        # 检查用户是否被禁言
        room = await sync_to_async(ChatRoom.objects.get)(id=self.room_id)
        mute_check = await sync_to_async(
            lambda: ChatMute.objects.filter(
                user=user,
                is_active=True
            ).filter(
                Q(room=room) | Q(mute_type='global', room__isnull=True)
            ).exclude(
                expires_at__lt=timezone.now()
            ).first()
        )()
        
        if mute_check:
            # 检查是否过期
            is_expired = await sync_to_async(mute_check.is_expired)()
            if is_expired:
                # 如果已过期，标记为不活跃
                mute_check.is_active = False
                await sync_to_async(mute_check.save)()
            else:
                # 用户被禁言
                expires_at_str = None
                if mute_check.expires_at:
                    expires_at_str = await sync_to_async(lambda: mute_check.expires_at.isoformat())()
                await self.send(
                    text_data=json.dumps(
                        {
                            'type': 'error',
                            'message': mute_check.reason or '您已被管理员禁言',
                            'muted': True,
                            'expires_at': expires_at_str,
                        }
                    )
                )
                return

        message = await sync_to_async(ChatMessage.objects.create)(
            room_id=self.room_id,
            user=user,
            content=sanitized_content,
            message_type=message_type,
            metadata=metadata,
        )
        
        # 重新获取消息对象并预加载关联数据，避免异步上下文中的同步查询
        message_with_relations = await sync_to_async(
            lambda: ChatMessage.objects.select_related('user', 'room').get(id=message.id)
        )()
        
        # 使用 sync_to_async 包装序列化器调用
        def serialize_message(msg):
            serializer = ChatMessageSerializer(msg)
            return serializer.data
        
        message_data = await sync_to_async(serialize_message)(message_with_relations)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message_data,
            },
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event['message']))

