"""
作品与互动模型
"""
from django.db import models
from django.utils import timezone
from apps.users.models import User


class Work(models.Model):
    """
    用户作品
    """

    VISIBILITY_PUBLIC = 'public'
    VISIBILITY_PRIVATE = 'private'
    VISIBILITY_CHOICES = [
        (VISIBILITY_PUBLIC, '公开'),
        (VISIBILITY_PRIVATE, '私密'),
    ]

    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_CHOICES = [
        (STATUS_PENDING, '待审核'),
        (STATUS_APPROVED, '已上架'),
        (STATUS_REJECTED, '已拒绝'),
    ]

    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='works',
        verbose_name='创作者'
    )
    title = models.CharField('标题', max_length=120)
    description = models.TextField('描述', blank=True)
    cover_url = models.URLField('封面地址', max_length=500)
    file_url = models.URLField('文件地址', max_length=500, blank=True)
    category = models.CharField('分类', max_length=50, blank=True)
    ai_type = models.CharField('AI类型', max_length=50, blank=True)
    tags = models.JSONField('标签', default=list, blank=True)
    price = models.PositiveIntegerField('价格（积分）', default=0)
    visibility = models.CharField(
        '可见性', max_length=20, choices=VISIBILITY_CHOICES, default=VISIBILITY_PUBLIC
    )
    status = models.CharField(
        '状态', max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True
    )
    likes_count = models.PositiveIntegerField('点赞数', default=0)
    favorites_count = models.PositiveIntegerField('收藏数', default=0)
    purchase_count = models.PositiveIntegerField('购买数', default=0)
    view_count = models.PositiveIntegerField('浏览量', default=0)
    is_featured = models.BooleanField('是否精选', default=False)
    review_comment = models.CharField('审核意见', max_length=255, blank=True)
    reject_reason = models.CharField('拒绝原因', max_length=255, blank=True)
    reviewed_at = models.DateTimeField('审核时间', null=True, blank=True)
    reviewer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='reviewed_works',
        verbose_name='审核人',
        null=True,
        blank=True,
    )
    is_blocked = models.BooleanField('是否屏蔽', default=False, db_index=True)
    block_reason = models.CharField('屏蔽原因', max_length=255, blank=True)
    blocked_at = models.DateTimeField('屏蔽时间', null=True, blank=True)
    blocked_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='blocked_works',
        verbose_name='屏蔽人',
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField('创建时间', default=timezone.now, db_index=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'works'
        verbose_name = '作品'
        verbose_name_plural = '作品'
        indexes = [
            models.Index(fields=['status', 'visibility']),
            models.Index(fields=['category', 'status']),
            models.Index(fields=['is_featured', 'status']),
            models.Index(fields=['is_blocked', 'status']),
        ]

    def __str__(self):
        return f"{self.title} ({self.user_id})"

    @property
    def is_free(self):
        return self.price == 0


class WorkLike(models.Model):
    """
    作品点赞记录
    """

    work = models.ForeignKey(
        Work, on_delete=models.CASCADE, related_name='like_records', verbose_name='作品'
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='liked_works', verbose_name='用户'
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'work_likes'
        verbose_name = '作品点赞'
        verbose_name_plural = '作品点赞'
        unique_together = ('work', 'user')
        indexes = [
            models.Index(fields=['user', 'work']),
        ]

    def __str__(self):
        return f"{self.user_id} ❤️ {self.work_id}"


class WorkFavorite(models.Model):
    """
    作品收藏记录
    """

    work = models.ForeignKey(
        Work, on_delete=models.CASCADE, related_name='favorite_records', verbose_name='作品'
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='favorite_works', verbose_name='用户'
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'work_favorites'
        verbose_name = '作品收藏'
        verbose_name_plural = '作品收藏'
        unique_together = ('work', 'user')
        indexes = [
            models.Index(fields=['user', 'work']),
        ]

    def __str__(self):
        return f"{self.user_id} ⭐ {self.work_id}"


class WorkDownloadToken(models.Model):
    """
    作品下载临时凭证
    """

    token = models.CharField('下载Token', max_length=64, unique=True)
    work = models.ForeignKey(Work, on_delete=models.CASCADE, related_name='download_tokens', verbose_name='作品')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='download_tokens', verbose_name='用户')
    expires_at = models.DateTimeField('过期时间')
    created_at = models.DateTimeField('创建时间', default=timezone.now)

    class Meta:
        db_table = 'work_download_tokens'
        verbose_name = '作品下载凭证'
        verbose_name_plural = '作品下载凭证'
        indexes = [
            models.Index(fields=['token']),
            models.Index(fields=['user', 'work']),
        ]

    def is_expired(self):
        return timezone.now() >= self.expires_at

