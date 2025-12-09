"""
积分系统模型
"""
from django.db import models
from django.conf import settings
from apps.users.models import User
import json


class ScoreAudit(models.Model):
    """
    积分审计表
    对应数据库表：score_audit_v3
    """
    FEATURE_CHOICES = [
        ('RECHARGE', '账户充值'),
        ('EXTRACT', '普通版AI提取'),
        ('PREMIUM_EXTRACT', '进阶版AI提取'),
        ('WORKFLOW_EXTRACT', '增强版AI提取'),
        ('WORKFLOW_SEAMLESS', 'AI接回位'),
        ('VECTORIZE', 'AI矢量化'),
        ('REPAINT', 'AI重绘'),
        ('MULTI_MODAL_EXTRACT', '多模态提取'),
        # 兼容旧的综合版编码，历史记录中可能仍然存在
        ('COMPREHENSIVE_EXTRACT', '多模态提取'),
        ('REFUND', '积分退款'),
        ('BONUS', '积分奖励'),
        ('MANUAL_ADD', '手动添加'),
        ('DB_EDIT', '数据库调整'),
        ('PURCHASE', '作品购买'),
        ('EARNINGS', '作品收益'),
    ]
    
    id = models.AutoField('ID', primary_key=True)
    username = models.CharField('用户名', max_length=50, db_index=True)
    feature = models.CharField('功能类型', max_length=50, choices=FEATURE_CHOICES, db_index=True)
    delta = models.IntegerField('积分变动量')  # 正数为增加，负数为减少
    before_score = models.IntegerField('变动前积分')
    after_score = models.IntegerField('变动后积分')
    extra = models.JSONField('额外信息', default=dict, blank=True)  # JSON格式存储额外信息
    ts = models.DateTimeField('时间戳', auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'score_audit_v3'
        verbose_name = '积分审计'
        verbose_name_plural = '积分审计'
        ordering = ['-ts']
        indexes = [
            models.Index(fields=['username', 'ts']),
            models.Index(fields=['feature', 'ts']),
        ]
    
    def __str__(self):
        return f"{self.username} - {self.get_feature_display()} - {self.delta}"
    
    @classmethod
    def create_audit(cls, username, feature, delta, before_score, after_score, extra=None):
        """
        创建积分审计记录
        """
        return cls.objects.create(
            username=username,
            feature=feature,
            delta=delta,
            before_score=before_score,
            after_score=after_score,
            extra=extra or {}
        )


class ScoreManager:
    """
    积分管理器
    提供积分操作的统一接口
    """
    
    @staticmethod
    def get_user_score(username):
        """获取用户积分"""
        try:
            user = User.objects.get(username=username)
            return user.count
        except User.DoesNotExist:
            return 0
    
    @staticmethod
    def add_score(username, amount, feature='MANUAL_ADD', extra=None):
        """
        增加积分
        """
        try:
            user = User.objects.get(username=username)
            before_score = user.count
            user.count += amount
            user.save(update_fields=['count'])
            after_score = user.count
            
            # 创建审计记录
            ScoreAudit.create_audit(
                username=username,
                feature=feature,
                delta=amount,
                before_score=before_score,
                after_score=after_score,
                extra=extra
            )
            
            return True, after_score
        except User.DoesNotExist:
            return False, 0
        except Exception as e:
            return False, 0
    
    @staticmethod
    def deduct_score(username, amount, feature='COST', extra=None, allow_zero=False):
        """
        扣除积分
        """
        try:
            user = User.objects.get(username=username)
            before_score = user.count
            
            # 检查余额
            if not allow_zero and user.count < amount:
                return False, before_score, '积分不足'
            
            user.count -= amount
            if user.count < 0:
                user.count = 0
            user.save(update_fields=['count'])
            after_score = user.count
            
            # 创建审计记录
            ScoreAudit.create_audit(
                username=username,
                feature=feature,
                delta=-amount,
                before_score=before_score,
                after_score=after_score,
                extra=extra
            )
            
            return True, after_score, '扣除成功'
        except User.DoesNotExist:
            return False, 0, '用户不存在'
        except Exception as e:
            return False, 0, str(e)
    
    @staticmethod
    def check_score(username, amount):
        """
        检查积分是否充足
        """
        try:
            user = User.objects.get(username=username)
            return user.count >= amount
        except User.DoesNotExist:
            return False

