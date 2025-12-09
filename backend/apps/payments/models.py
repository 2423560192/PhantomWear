"""
支付系统模型
"""
from django.db import models
from django.utils import timezone
from apps.users.models import User


class RechargePackage(models.Model):
    """
    充值套餐模型
    """
    package_id = models.CharField('套餐ID', max_length=20, unique=True, primary_key=True)
    name = models.CharField('套餐名称', max_length=100)
    price = models.DecimalField('价格', max_digits=10, decimal_places=2)
    score = models.IntegerField('积分数量')
    is_active = models.BooleanField('是否启用', default=True)
    sort_order = models.IntegerField('排序', default=0, help_text='数字越小越靠前')
    description = models.TextField('描述', blank=True, help_text='套餐描述信息')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        db_table = 'recharge_packages'
        verbose_name = '充值套餐'
        verbose_name_plural = '充值套餐'
        ordering = ['sort_order', 'price']
    
    def __str__(self):
        return f"{self.name} - ¥{self.price} ({self.score}积分)"


class PaymentOrder(models.Model):
    """
    支付订单模型
    """
    STATUS_CHOICES = [
        ('pending', '待支付'),
        ('paid', '已支付'),
        ('failed', '支付失败'),
        ('cancelled', '已取消'),
    ]
    
    order_id = models.CharField('订单号', max_length=100, unique=True, primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payment_orders')
    package_id = models.CharField('套餐ID', max_length=20)
    amount = models.DecimalField('支付金额', max_digits=10, decimal_places=2)
    score = models.IntegerField('积分数量')
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField('支付方式', max_length=20, default='wechat')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    paid_at = models.DateTimeField('支付时间', null=True, blank=True)
    extra = models.JSONField('额外信息', default=dict, blank=True)
    
    class Meta:
        db_table = 'payment_orders'
        verbose_name = '支付订单'
        verbose_name_plural = '支付订单'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.order_id} - {self.user.username} - {self.status}"

