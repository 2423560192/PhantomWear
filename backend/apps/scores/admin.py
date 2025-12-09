"""
积分管理后台
"""
from django.contrib import admin
from .models import ScoreAudit


@admin.register(ScoreAudit)
class ScoreAuditAdmin(admin.ModelAdmin):
    list_display = ['id', 'username', 'feature', 'delta', 'before_score', 'after_score', 'ts']
    list_filter = ['feature', 'ts']
    search_fields = ['username']
    readonly_fields = ['ts']
    date_hierarchy = 'ts'
    ordering = ['-ts']

