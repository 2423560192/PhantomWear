"""
AI任务模型
"""
from django.db import models
from django.utils import timezone
from apps.users.models import User


class AITask(models.Model):
    """
    AI任务模型 - 跟踪异步任务状态
    """
    STATUS_QUEUED = 'queued'
    STATUS_PENDING = 'pending'
    STATUS_PROCESSING = 'processing'
    STATUS_COMPLETED = 'completed'
    STATUS_FAILED = 'failed'
    STATUS_CANCELLED = 'cancelled'
    
    STATUS_CHOICES = [
        (STATUS_QUEUED, '排队中'),
        (STATUS_PENDING, '等待处理'),
        (STATUS_PROCESSING, '处理中'),
        (STATUS_COMPLETED, '已完成'),
        (STATUS_FAILED, '失败'),
        (STATUS_CANCELLED, '已取消'),
    ]
    
    TASK_TYPE_EXTRACT_BASIC = 'EXTRACT_BASIC'
    TASK_TYPE_EXTRACT_PREMIUM = 'EXTRACT_PREMIUM'
    TASK_TYPE_EXTRACT_ENHANCED = 'EXTRACT_ENHANCED'
    TASK_TYPE_EXTRACT_ADVANCED = 'EXTRACT_ADVANCED'
    TASK_TYPE_EXTRACT_COMPREHENSIVE = 'EXTRACT_COMPREHENSIVE'
    TASK_TYPE_SEAMLESS = 'SEAMLESS'
    TASK_TYPE_VECTORIZE = 'VECTORIZE'
    TASK_TYPE_REPAINT = 'REPAINT'
    
    TASK_TYPE_CHOICES = [
        (TASK_TYPE_EXTRACT_BASIC, '普通版AI提取'),
        (TASK_TYPE_EXTRACT_PREMIUM, '进阶版AI提取'),
        (TASK_TYPE_EXTRACT_ENHANCED, '增强版AI提取'),
        (TASK_TYPE_EXTRACT_ADVANCED, '进阶版Pro AI提取'),
        (TASK_TYPE_EXTRACT_COMPREHENSIVE, '多模态提取AI提取'),
        (TASK_TYPE_SEAMLESS, 'AI接回位'),
        (TASK_TYPE_VECTORIZE, 'AI矢量化'),
        (TASK_TYPE_REPAINT, 'AI重绘'),
    ]
    
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='ai_tasks',
        verbose_name='用户'
    )
    task_type = models.CharField(
        '任务类型',
        max_length=50,
        choices=TASK_TYPE_CHOICES,
        db_index=True
    )
    status = models.CharField(
        '任务状态',
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True
    )
    celery_task_id = models.CharField(
        'Celery任务ID',
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        db_index=True
    )
    
    # 任务参数
    image_path = models.CharField('图片路径', max_length=500, blank=True)
    prompt = models.TextField('提示词', blank=True)
    count = models.IntegerField('生成数量', default=1)
    task_no = models.IntegerField('任务编号', default=1)
    
    # 任务结果
    output_path = models.CharField('输出路径', max_length=500, blank=True)
    output_paths = models.JSONField('输出路径列表', default=list, blank=True)
    backup_path = models.CharField('备份路径', max_length=500, blank=True)
    error_message = models.TextField('错误信息', blank=True)
    logs = models.JSONField('处理日志', default=list, blank=True)
    extra_params = models.JSONField('额外参数', default=dict, blank=True)
    
    # 积分相关
    cost = models.IntegerField('消耗积分', default=0)
    score_deducted = models.BooleanField('已扣除积分', default=False)
    
    # 时间戳
    created_at = models.DateTimeField('创建时间', default=timezone.now, db_index=True)
    started_at = models.DateTimeField('开始时间', null=True, blank=True)
    completed_at = models.DateTimeField('完成时间', null=True, blank=True)
    
    class Meta:
        db_table = 'ai_tasks'
        verbose_name = 'AI任务'
        verbose_name_plural = 'AI任务'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status', '-created_at']),
            models.Index(fields=['task_type', 'status', '-created_at']),
            models.Index(fields=['status', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_task_type_display()} - {self.get_status_display()}"
    
    @property
    def duration(self):
        """计算任务执行时长（秒）"""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        elif self.started_at:
            return (timezone.now() - self.started_at).total_seconds()
        return None


class PromptTemplate(models.Model):
    """
    提示词模板模型
    用于存储和管理AI功能的提示词模板
    """
    TEMPLATE_TYPE_EXTRACT_BASIC = 'extract_basic'
    TEMPLATE_TYPE_EXTRACT_PREMIUM = 'extract_premium'
    TEMPLATE_TYPE_EXTRACT_ENHANCED = 'extract_enhanced'
    TEMPLATE_TYPE_EXTRACT_ADVANCED = 'extract_advanced'
    TEMPLATE_TYPE_EXTRACT_COMPREHENSIVE = 'extract_comprehensive'
    TEMPLATE_TYPE_SEAMLESS = 'seamless'
    
    TEMPLATE_TYPE_CHOICES = [
        (TEMPLATE_TYPE_EXTRACT_BASIC, '普通版提取'),
        (TEMPLATE_TYPE_EXTRACT_PREMIUM, '进阶版提取'),
        (TEMPLATE_TYPE_EXTRACT_ENHANCED, '增强版提取'),
        (TEMPLATE_TYPE_EXTRACT_ADVANCED, '进阶版Pro提取'),
        (TEMPLATE_TYPE_EXTRACT_COMPREHENSIVE, '多模态提取'),
        (TEMPLATE_TYPE_SEAMLESS, '接回位'),
    ]
    
    id = models.BigAutoField(primary_key=True)
    name = models.CharField('模板名称', max_length=100, db_index=True)
    template_type = models.CharField(
        '模板类型',
        max_length=50,
        choices=TEMPLATE_TYPE_CHOICES,
        db_index=True
    )
    prompt = models.TextField('提示词内容')
    description = models.CharField('描述', max_length=255, blank=True)
    is_default = models.BooleanField('是否默认', default=False, help_text='每个类型只能有一个默认模板')
    is_active = models.BooleanField('是否启用', default=True, db_index=True)
    is_visible_to_frontend = models.BooleanField('前端可见', default=True, db_index=True, help_text='是否在前端模板选择列表中显示（通用提示词等隐藏模板设为False）')
    order = models.IntegerField('排序', default=0, help_text='数字越小越靠前')
    
    # 创建和更新时间
    created_at = models.DateTimeField('创建时间', default=timezone.now)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_prompt_templates',
        verbose_name='创建人'
    )
    
    class Meta:
        db_table = 'prompt_templates'
        verbose_name = '提示词模板'
        verbose_name_plural = '提示词模板'
        ordering = ['template_type', 'order', 'name']
        unique_together = [['template_type', 'name']]
        indexes = [
            models.Index(fields=['template_type', 'is_active', 'order']),
            models.Index(fields=['template_type', 'is_default']),
        ]
    
    def __str__(self):
        return f"{self.get_template_type_display()} - {self.name}"
    
    def save(self, *args, **kwargs):
        # 如果设置为默认，需要将同类型的其他模板取消默认
        if self.is_default:
            PromptTemplate.objects.filter(
                template_type=self.template_type,
                is_default=True
            ).exclude(pk=self.pk if self.pk else None).update(is_default=False)
        super().save(*args, **kwargs)

