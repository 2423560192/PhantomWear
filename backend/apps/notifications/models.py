from django.db import models
from django.utils import timezone

from apps.users.models import User


class SystemNotice(models.Model):
    """
    系统通知（面向所有用户展示）
    """

    LEVEL_INFO = 'info'
    LEVEL_WARNING = 'warning'
    LEVEL_IMPORTANT = 'important'
    LEVEL_CHOICES = [
        (LEVEL_INFO, '普通'),
        (LEVEL_WARNING, '提示'),
        (LEVEL_IMPORTANT, '重要'),
    ]

    id = models.BigAutoField(primary_key=True)
    title = models.CharField('标题', max_length=200)
    content = models.TextField('内容')
    level = models.CharField('级别', max_length=20, choices=LEVEL_CHOICES, default=LEVEL_INFO)
    is_pinned = models.BooleanField('是否置顶', default=False, db_index=True)
    is_active = models.BooleanField('是否启用', default=True, db_index=True)
    created_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='created_notices',
        verbose_name='创建人',
    )
    created_at = models.DateTimeField('创建时间', default=timezone.now, db_index=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'system_notices'
        verbose_name = '系统通知'
        verbose_name_plural = '系统通知'
        ordering = ['-is_pinned', '-created_at']

    def __str__(self):
        return self.title


