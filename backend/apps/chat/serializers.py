"""
聊天序列化器
"""
from rest_framework import serializers
from django.utils import timezone

from apps.users.serializers import UserSerializer
from .models import ChatRoom, ChatMessage, ChatEmoji


class ChatRoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatRoom
        fields = ['id', 'name', 'description', 'is_active']
        read_only_fields = fields


class ChatMessageSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    room = ChatRoomSerializer(read_only=True)

    class Meta:
        model = ChatMessage
        fields = ['id', 'room', 'user', 'content', 'message_type', 'metadata', 'created_at']
        read_only_fields = fields


class ChatMessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ['content', 'message_type', 'metadata']

    def validate_content(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError('消息内容不能为空')
        if len(value) > 2000:
            raise serializers.ValidationError('消息内容不能超过2000字符')
        return value.strip()


class ChatEmojiSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatEmoji
        fields = ['id', 'emoji', 'order', 'created_at']
        read_only_fields = ['id', 'created_at']


class ChatEmojiCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatEmoji
        fields = ['emoji', 'order']

    def validate_emoji(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError('表情不能为空')
        if len(value) > 20:
            raise serializers.ValidationError('表情长度不能超过20个字符')
        return value.strip()

