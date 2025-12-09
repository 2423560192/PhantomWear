"""
用户模型
"""
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.utils import timezone
import bcrypt


class UserManager(BaseUserManager):
    """用户管理器"""
    
    def create_user(self, username, password=None, **extra_fields):
        """创建普通用户"""
        if not username:
            raise ValueError('用户名不能为空')
        
        user = self.model(username=username, **extra_fields)
        if password:
            user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, username, password=None, **extra_fields):
        """创建超级用户"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(username, password, **extra_fields)


class User(AbstractBaseUser):
    """
    用户模型
    对应数据库表：zfy_user_v5
    """
    username = models.CharField('用户名', max_length=50, unique=True, primary_key=True)
    phone = models.CharField('手机号', max_length=20, unique=True, null=True, blank=True)
    email = models.EmailField('邮箱', unique=True, null=True, blank=True)
    password = models.CharField('密码', max_length=255)  # bcrypt加密后的密码
    
    # 积分相关
    count = models.IntegerField('积分余额', default=0)
    
    # 状态字段
    is_active = models.BooleanField('是否激活', default=True)
    is_staff = models.BooleanField('是否员工', default=False)
    is_superuser = models.BooleanField('是否超级用户', default=False)
    
    # 时间字段
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    last_login = models.DateTimeField('最后登录时间', null=True, blank=True)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []
    
    class Meta:
        db_table = 'zfy_user_v5'
        verbose_name = '用户'
        verbose_name_plural = '用户'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.username
    
    def set_password(self, raw_password):
        """设置密码（bcrypt加密）"""
        salt = bcrypt.gensalt()
        self.password = bcrypt.hashpw(raw_password.encode('utf-8'), salt).decode('utf-8')
    
    def check_password(self, raw_password):
        """验证密码"""
        try:
            return bcrypt.checkpw(
                raw_password.encode('utf-8'),
                self.password.encode('utf-8')
            )
        except Exception:
            return False
    
    def has_perm(self, perm, obj=None):
        return self.is_superuser
    
    def has_module_perms(self, app_label):
        return self.is_superuser


class OTPCode(models.Model):
    """
    OTP验证码模型
    """
    target = models.CharField('目标（手机号/邮箱）', max_length=100, db_index=True)
    code = models.CharField('验证码', max_length=10)
    expires_at = models.DateTimeField('过期时间', db_index=True)
    used = models.BooleanField('是否已使用', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    
    class Meta:
        db_table = 'otp_codes'
        verbose_name = 'OTP验证码'
        verbose_name_plural = 'OTP验证码'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.target} - {self.code}"
    
    def is_expired(self):
        """检查是否过期"""
        return timezone.now() > self.expires_at
    
    def is_valid(self):
        """检查是否有效（未使用且未过期）"""
        return not self.used and not self.is_expired()

