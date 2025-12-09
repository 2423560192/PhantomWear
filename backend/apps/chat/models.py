"""
聊天模块模型
"""
from django.db import models
from django.utils import timezone

from apps.users.models import User


class ChatRoom(models.Model):
    """
    聊天室
    """

    id = models.BigAutoField(primary_key=True)
    name = models.CharField('名称', max_length=100)
    description = models.CharField('简介', max_length=255, blank=True)
    is_active = models.BooleanField('是否启用', default=True, db_index=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_rooms',
        verbose_name='创建人',
    )
    created_at = models.DateTimeField('创建时间', default=timezone.now, db_index=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'chat_rooms'
        verbose_name = '聊天室'
        verbose_name_plural = '聊天室'
        ordering = ['name']

    def __str__(self):
        return self.name


class ChatMessage(models.Model):
    """
    聊天消息
    """

    TYPE_TEXT = 'text'
    TYPE_SYSTEM = 'system'
    TYPE_IMAGE = 'image'
    TYPE_CHOICES = [
        (TYPE_TEXT, '文本'),
        (TYPE_SYSTEM, '系统'),
        (TYPE_IMAGE, '图片'),
    ]

    id = models.BigAutoField(primary_key=True)
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages', verbose_name='聊天室')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_messages', verbose_name='发送者')
    content = models.TextField('内容')
    message_type = models.CharField('消息类型', max_length=20, choices=TYPE_CHOICES, default=TYPE_TEXT)
    metadata = models.JSONField('扩展数据', default=dict, blank=True)
    created_at = models.DateTimeField('发送时间', default=timezone.now, db_index=True)

    class Meta:
        db_table = 'chat_messages'
        verbose_name = '聊天消息'
        verbose_name_plural = '聊天消息'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['room', '-created_at']),
        ]

    def __str__(self):
        return f"{self.room_id} - {self.user_id}: {self.content[:20]}"


class ChatMute(models.Model):
    """
    聊天禁言记录
    """
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_mutes', verbose_name='被禁言用户')
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='muted_users', verbose_name='聊天室', null=True, blank=True)
    muted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='mute_actions', verbose_name='操作管理员')
    reason = models.CharField('禁言原因', max_length=255, blank=True)
    mute_type = models.CharField('禁言类型', max_length=20, choices=[
        ('room', '房间禁言'),
        ('global', '全局禁言'),
    ], default='room')
    expires_at = models.DateTimeField('解禁时间', null=True, blank=True, db_index=True)
    is_active = models.BooleanField('是否生效', default=True, db_index=True)
    created_at = models.DateTimeField('创建时间', default=timezone.now, db_index=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'chat_mutes'
        verbose_name = '聊天禁言'
        verbose_name_plural = '聊天禁言'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_active', '-expires_at']),
            models.Index(fields=['room', 'is_active']),
        ]

    def __str__(self):
        room_name = self.room.name if self.room else '全局'
        return f"{self.user.username} - {room_name} - {self.mute_type}"

    def is_expired(self):
        """检查是否已过期"""
        if not self.expires_at:
            return False
        return timezone.now() > self.expires_at

    def is_valid(self):
        """检查是否仍然有效"""
        return self.is_active and not self.is_expired()


class ChatForbiddenWord(models.Model):
    """
    聊天室违禁词
    """

    id = models.BigAutoField(primary_key=True)
    word = models.CharField('违禁词', max_length=64, unique=True)
    is_active = models.BooleanField('是否启用', default=True, db_index=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_forbidden_words',
        verbose_name='创建人',
    )
    created_at = models.DateTimeField('创建时间', default=timezone.now, db_index=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'chat_forbidden_words'
        verbose_name = '聊天违禁词'
        verbose_name_plural = '聊天违禁词'
        ordering = ['-created_at']

    def __str__(self):
        return self.word

    def save(self, *args, **kwargs):
        result = super().save(*args, **kwargs)
        from .utils import invalidate_forbidden_words_cache

        invalidate_forbidden_words_cache()
        return result

    def delete(self, *args, **kwargs):
        result = super().delete(*args, **kwargs)
        from .utils import invalidate_forbidden_words_cache

        invalidate_forbidden_words_cache()
        return result


class ChatEmoji(models.Model):
    """
    用户收藏的表情
    """
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='saved_emojis',
        verbose_name='用户'
    )
    emoji = models.CharField('表情', max_length=20, db_index=True)
    order = models.IntegerField('排序', default=0, db_index=True)
    created_at = models.DateTimeField('收藏时间', default=timezone.now, db_index=True)

    class Meta:
        db_table = 'chat_emojis'
        verbose_name = '收藏表情'
        verbose_name_plural = '收藏表情'
        ordering = ['-order', '-created_at']
        unique_together = [['user', 'emoji']]
        indexes = [
            models.Index(fields=['user', '-order', '-created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.emoji}"
