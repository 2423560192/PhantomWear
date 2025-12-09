"""
用户管理后台
"""
from django.contrib import admin
from .models import User, OTPCode


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'phone', 'email', 'count', 'is_active', 'created_at', 'last_login']
    list_filter = ['is_active', 'is_staff', 'is_superuser', 'created_at']
    search_fields = ['username', 'phone', 'email']
    readonly_fields = ['created_at', 'updated_at', 'last_login']
    fieldsets = (
        ('基本信息', {
            'fields': ('username', 'phone', 'email', 'password')
        }),
        ('积分信息', {
            'fields': ('count',)
        }),
        ('状态', {
            'fields': ('is_active', 'is_staff', 'is_superuser')
        }),
        ('时间信息', {
            'fields': ('created_at', 'updated_at', 'last_login')
        }),
    )


@admin.register(OTPCode)
class OTPCodeAdmin(admin.ModelAdmin):
    list_display = ['target', 'code', 'used', 'expires_at', 'created_at']
    list_filter = ['used', 'expires_at', 'created_at']
    search_fields = ['target', 'code']
    readonly_fields = ['created_at']

