"""
交易模块模型
"""
from django.db import models
from django.conf import settings
from django.utils import timezone

from apps.users.models import User
from apps.works.models import Work


class WorkPurchase(models.Model):
    """
    作品购买记录
    """

    STATUS_COMPLETED = 'completed'
    STATUS_REFUNDED = 'refunded'
    STATUS_CHOICES = [
        (STATUS_COMPLETED, '已完成'),
        (STATUS_REFUNDED, '已退款'),
    ]

    id = models.BigAutoField(primary_key=True)
    order_no = models.CharField('交易号', max_length=64, unique=True)
    work = models.ForeignKey(Work, on_delete=models.CASCADE, related_name='purchases', verbose_name='作品')
    buyer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='work_purchases', verbose_name='购买者'
    )
    creator = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='work_sales', verbose_name='创作者'
    )
    price = models.PositiveIntegerField('价格（积分）')
    creator_share = models.PositiveIntegerField('创作者分成', default=0)
    platform_share = models.PositiveIntegerField('平台分成', default=0)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default=STATUS_COMPLETED)
    extra = models.JSONField('额外信息', default=dict, blank=True)
    created_at = models.DateTimeField('创建时间', default=timezone.now, db_index=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'work_purchases'
        verbose_name = '作品购买记录'
        verbose_name_plural = '作品购买记录'
        unique_together = ('work', 'buyer')
        indexes = [
            models.Index(fields=['buyer', 'created_at']),
            models.Index(fields=['creator', 'created_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.order_no} - {self.work_id} - {self.buyer_id}"

    @classmethod
    def split_amount(cls, price):
        creator_ratio = settings.WORK_SPLIT_RATIO.get('creator', 0.7)
        platform_ratio = settings.WORK_SPLIT_RATIO.get('platform', 0.3)
        creator_share = int(round(price * creator_ratio))
        platform_share = int(round(price * platform_ratio))
        diff = price - creator_share - platform_share
        if diff != 0:
            creator_share += diff
        return creator_share, platform_share


