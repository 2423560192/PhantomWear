"""
管理员应用配置
"""
from django.apps import AppConfig


class AdminConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.admin'
    label = 'admin_api'  # 避免与Django内置admin冲突
    verbose_name = '管理员API'

