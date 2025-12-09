"""
广告模块模型
"""
from django.db import models
from django.utils import timezone


class Ad(models.Model):
    """
    广告位
    """

    POSITION_HOME_BANNER = 'home_banner'
    POSITION_HOME_SIDEBAR = 'home_sidebar'
    POSITION_WORKS_SIDEBAR = 'works_sidebar'
    POSITION_CHOICES = [
        (POSITION_HOME_BANNER, '首页横幅'),
        (POSITION_HOME_SIDEBAR, '首页侧边'),
        (POSITION_WORKS_SIDEBAR, '作品页侧边'),
    ]

    STATUS_DRAFT = 'draft'
    STATUS_ACTIVE = 'active'
    STATUS_PAUSED = 'paused'
    STATUS_CHOICES = [
        (STATUS_DRAFT, '草稿'),
        (STATUS_ACTIVE, '上线'),
        (STATUS_PAUSED, '暂停'),
    ]

    id = models.BigAutoField(primary_key=True)
    title = models.CharField('广告标题', max_length=160)
    description = models.CharField('广告描述', max_length=255, blank=True)
    image_url = models.URLField('图片地址', max_length=500)
    link_url = models.URLField('跳转链接', max_length=500, blank=True)
    position = models.CharField('投放位置', max_length=50, choices=POSITION_CHOICES, default=POSITION_HOME_BANNER)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT, db_index=True)
    priority = models.IntegerField('排序优先级', default=0, help_text='值越大越靠前')
    start_time = models.DateTimeField('开始时间', null=True, blank=True)
    end_time = models.DateTimeField('结束时间', null=True, blank=True)
    impressions = models.PositiveIntegerField('曝光量', default=0)
    clicks = models.PositiveIntegerField('点击量', default=0)
    last_click_at = models.DateTimeField('最后点击时间', null=True, blank=True)
    created_at = models.DateTimeField('创建时间', default=timezone.now, db_index=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'ads'
        verbose_name = '广告'
        verbose_name_plural = '广告'
        ordering = ['-priority', '-created_at']
        indexes = [
            models.Index(fields=['position', 'status']),
        ]

    def __str__(self):
        return f"{self.title} ({self.position})"

    @property
    def is_active(self):
        now = timezone.now()
        if self.status != self.STATUS_ACTIVE:
            return False
        if self.start_time and self.start_time > now:
            return False
        if self.end_time and self.end_time < now:
            return False
        return True

