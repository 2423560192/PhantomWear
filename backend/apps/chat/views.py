"""
聊天模块HTTP视图
"""
from django.db.models import Q
from django.utils import timezone
from django.conf import settings
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import get_object_or_404
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
import os
import uuid
from pathlib import Path

from .models import ChatRoom, ChatMessage, ChatMute, ChatEmoji
from .serializers import (
    ChatRoomSerializer, ChatMessageSerializer, ChatMessageCreateSerializer,
    ChatEmojiSerializer, ChatEmojiCreateSerializer
)
from .utils import get_active_forbidden_words, mask_forbidden_words


def _save_chat_image(image_file, user) -> str:
    """
    保存聊天图片到 MEDIA_ROOT/chat_images/ 目录，并返回相对URL路径
    """
    media_root = Path(getattr(settings, "MEDIA_ROOT", "media"))
    upload_dir = media_root / "chat_images"
    if user and getattr(user, "username", None):
        # 按用户名分目录，避免单目录过多文件
        upload_dir = upload_dir / user.username
    upload_dir.mkdir(parents=True, exist_ok=True)

    ext = Path(image_file.name).suffix or ".png"
    filename = f"{uuid.uuid4().hex}{ext}"
    file_path = upload_dir / filename

    with open(file_path, "wb") as f:
        for chunk in image_file.chunks():
            f.write(chunk)

    # 构造可访问的URL（基于 MEDIA_URL）
    media_url = getattr(settings, "MEDIA_URL", "/media/")
    relative_path = file_path.relative_to(media_root).as_posix()
    return f"{media_url}{relative_path}"


@extend_schema(
    tags=['聊天系统'],
    summary='获取聊天室列表',
    description='获取所有活跃的聊天室列表',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': [
                    {
                        'id': 1,
                        'name': '聊天室1',
                        'description': '聊天室描述'
                    }
                ]
            }
        }
    }
)
class ChatRoomListView(generics.ListAPIView):
    queryset = ChatRoom.objects.filter(is_active=True).order_by('name')
    serializer_class = ChatRoomSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None  # 禁用分页，返回数组格式
    
    def list(self, request, *args, **kwargs):
        # 确保至少有一个公共聊天室
        self._ensure_default_room()
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    def _ensure_default_room(self):
        """
        确保存在默认的公共聊天室
        """
        default_room, created = ChatRoom.objects.get_or_create(
            name='公共聊天室',
            defaults={
                'description': '欢迎来到公共聊天室！在这里可以自由交流，分享创作心得。',
                'is_active': True,
                'created_by': None,  # 系统创建的
            }
        )
        if created:
            import logging
            logger = logging.getLogger(__name__)
            logger.info(f'自动创建默认公共聊天室: {default_room.id}')


@extend_schema(
    tags=['聊天系统'],
    summary='获取聊天室消息',
    description='获取指定聊天室的消息列表，支持限制返回数量',
    parameters=[
        OpenApiParameter('limit', OpenApiTypes.INT, description='返回消息数量限制（1-100）'),
    ],
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': [
                    {
                        'id': 1,
                        'content': '消息内容',
                        'user': {'username': 'user1'},
                        'created_at': '2024-01-01T12:00:00Z'
                    }
                ]
            }
        },
        404: {'description': '聊天室不存在'}
    }
)
class ChatRoomMessagesView(generics.ListAPIView):
    serializer_class = ChatMessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        room = get_object_or_404(ChatRoom, pk=self.kwargs['pk'], is_active=True)
        queryset = room.messages.select_related('user').order_by('-created_at')
        limit = self.request.query_params.get('limit')
        if limit:
            try:
                limit = max(1, min(int(limit), 100))
            except ValueError:
                limit = None
            if limit:
                queryset = queryset[:limit]
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


@extend_schema(
    tags=['聊天系统'],
    summary='发送消息',
    description='向指定聊天室发送消息，支持文本或图片消息，消息会通过WebSocket广播给所有在线用户',
    responses={
        201: {
            'description': '发送成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'id': 1,
                        'content': '消息内容',
                        'user': {'username': 'user1'},
                        'created_at': '2024-01-01T12:00:00Z'
                    }
                }
            }
        },
        404: {'description': '聊天室不存在'}
    }
)
class ChatSendMessageView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        room = get_object_or_404(ChatRoom, pk=pk, is_active=True)
        image_file = request.FILES.get("image")

        # 兼容文本与图片两种消息：
        # - 如果有图片，则message_type固定为 image，content 允许使用占位文本
        # - 元数据中写入 image_url 和可选的文本说明
        if image_file:
            raw_content = str(request.data.get("content") or "[图片]")
            raw_metadata = request.data.get("metadata") or {}
            # metadata 可能是JSON字符串，尝试解析
            if isinstance(raw_metadata, str):
                import json

                try:
                    raw_metadata = json.loads(raw_metadata) or {}
                except json.JSONDecodeError:
                    raw_metadata = {}

            # 只让序列化器校验 content/metadata，message_type 由视图强制设置
            payload = {
                "content": raw_content,
                "metadata": raw_metadata,
            }
            serializer = ChatMessageCreateSerializer(data=payload)
            serializer.is_valid(raise_exception=True)
            content = serializer.validated_data["content"].strip()
            message_type = ChatMessage.TYPE_IMAGE
            metadata = serializer.validated_data.get("metadata") or {}
        else:
            serializer = ChatMessageCreateSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            content = serializer.validated_data["content"].strip()
            message_type = serializer.validated_data.get(
                "message_type", ChatMessage.TYPE_TEXT
            )
            metadata = serializer.validated_data.get("metadata") or {}

        content, violations = mask_forbidden_words(content)
        warning_payload = None
        if violations:
            warning_payload = {
                'message': '消息包含违禁词，已自动替换',
                'forbidden_words': violations
            }

        # 检查用户是否被禁言
        mute_check = ChatMute.objects.filter(
            user=request.user,
            is_active=True
        ).filter(
            Q(room=room) | Q(mute_type='global', room__isnull=True)
        ).exclude(
            expires_at__lt=timezone.now()
        ).first()
        
        if mute_check:
            if mute_check.is_expired():
                # 如果已过期，标记为不活跃
                mute_check.is_active = False
                mute_check.save()
            else:
                # 用户被禁言
                mute_info = {
                    'muted': True,
                    'reason': mute_check.reason or '您已被管理员禁言',
                    'expires_at': mute_check.expires_at.isoformat() if mute_check.expires_at else None,
                }
                return Response({
                    'success': False,
                    'message': mute_info['reason'],
                    'data': mute_info
                }, status=status.HTTP_403_FORBIDDEN)

        # 如果有图片，先保存图片并写入metadata
        if image_file:
            image_url = _save_chat_image(image_file, request.user)
            # 在metadata中写入 image_url，并保留可选的文本说明
            metadata = metadata or {}
            metadata["image_url"] = image_url

        message = ChatMessage.objects.create(
            room=room,
            user=request.user,
            content=content,
            message_type=message_type,
            metadata=metadata,
        )
        
        # 重新获取消息对象并预加载关联数据，避免序列化时的额外查询
        message = ChatMessage.objects.select_related('user', 'room').get(id=message.id)
        message_data = ChatMessageSerializer(message).data

        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f'chat_{room.id}',
            {
                'type': 'chat_message',
                'message': message_data,
            },
        )

        response_payload = {'success': True, 'data': message_data}
        if warning_payload:
            response_payload['warning'] = warning_payload

        return Response(response_payload, status=status.HTTP_201_CREATED)


@extend_schema(
    tags=['聊天系统'],
    summary='获取违禁词列表',
    description='返回当前启用的聊天室违禁词，用于前端本地过滤'
)
class ChatForbiddenWordListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response({
            'success': True,
            'data': {
                'words': get_active_forbidden_words()
            }
        })


@extend_schema(
    tags=['聊天系统'],
    summary='获取用户收藏的表情',
    description='获取当前用户收藏的所有表情列表'
)
class ChatEmojiListView(generics.ListAPIView):
    serializer_class = ChatEmojiSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        return ChatEmoji.objects.filter(user=self.request.user).order_by('-order', '-created_at')

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })


@extend_schema(
    tags=['聊天系统'],
    summary='保存表情',
    description='将表情保存到用户收藏列表',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'emoji': {'type': 'string', 'description': '表情字符'},
                'order': {'type': 'integer', 'description': '排序权重（可选）'}
            },
            'required': ['emoji']
        }
    }
)
class ChatEmojiCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChatEmojiCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        emoji = serializer.validated_data['emoji']
        order = serializer.validated_data.get('order', 0)

        # 检查是否已存在
        emoji_obj, created = ChatEmoji.objects.get_or_create(
            user=request.user,
            emoji=emoji,
            defaults={'order': order}
        )

        if not created:
            # 如果已存在，更新排序
            emoji_obj.order = order
            emoji_obj.save()

        return Response({
            'success': True,
            'data': ChatEmojiSerializer(emoji_obj).data
        }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


@extend_schema(
    tags=['聊天系统'],
    summary='删除表情',
    description='从用户收藏列表中删除表情'
)
class ChatEmojiDeleteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, pk):
        emoji_obj = get_object_or_404(ChatEmoji, pk=pk, user=request.user)
        emoji_obj.delete()
        return Response({
            'success': True,
            'message': '表情已删除'
        })


@extend_schema(
    tags=['聊天系统'],
    summary='获取聊天室在线人数',
    description='获取指定聊天室的当前在线人数',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'room_id': 1,
                        'online_count': 5
                    }
                }
            }
        },
        404: {'description': '聊天室不存在'}
    }
)
class ChatRoomOnlineCountView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        room = get_object_or_404(ChatRoom, pk=pk, is_active=True)
        online_count_key = f'chat:online_count:{room.id}'
        
        # 从Redis获取在线人数计数器
        online_count = 0
        try:
            import redis
            from django.conf import settings
            
            redis_host = getattr(settings, 'REDIS_HOST', 'localhost')
            redis_port = getattr(settings, 'REDIS_PORT', 6379)
            redis_password = getattr(settings, 'REDIS_PASSWORD', None)
            
            # 连接Redis
            if redis_password:
                redis_client = redis.Redis(
                    host=redis_host,
                    port=redis_port,
                    password=redis_password,
                    decode_responses=True
                )
            else:
                redis_client = redis.Redis(
                    host=redis_host,
                    port=redis_port,
                    decode_responses=True
                )
            
            # 获取在线人数计数器的值
            count = redis_client.get(online_count_key)
            if count:
                online_count = int(count)
            else:
                online_count = 0
                
        except Exception as e:
            # 如果获取失败，记录错误并返回0
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f'获取在线人数失败: {e}', exc_info=True)
            online_count = 0
        
        return Response({
            'success': True,
            'data': {
                'room_id': room.id,
                'online_count': online_count
            }
        })

