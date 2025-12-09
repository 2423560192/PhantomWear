"""
AI模块管理后台
"""
from django.contrib import admin
from .models import PromptTemplate


@admin.register(PromptTemplate)
class PromptTemplateAdmin(admin.ModelAdmin):
    """提示词模板管理"""
    list_display = [
        'id',
        'name',
        'template_type',
        'is_default',
        'is_active',
        'is_visible_to_frontend',
        'order',
        'created_at',
        'updated_at',
        'created_by'
    ]
    list_filter = ['template_type', 'is_active', 'is_default', 'is_visible_to_frontend', 'created_at']
    search_fields = ['name', 'description', 'prompt']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'template_type', 'description')
        }),
        ('提示词内容', {
            'fields': ('prompt',)
        }),
        ('设置', {
            'fields': ('is_default', 'is_active', 'is_visible_to_frontend', 'order'),
            'description': 'is_visible_to_frontend: 设为False时，模板不会在前端显示（用于通用提示词等隐藏模板）'
        }),
        ('创建信息', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """保存时自动设置创建人"""
        if not change:  # 新建时
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
    
    def get_queryset(self, request):
        """优化查询"""
        return super().get_queryset(request).select_related('created_by')



