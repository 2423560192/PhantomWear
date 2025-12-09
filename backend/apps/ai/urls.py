"""
AI功能URL路由
"""
from django.urls import path
from . import views
from . import history_views

urlpatterns = [
    path('extract-basic/', views.extract_basic, name='ai-extract-basic'),
    path('extract-basic/history/', history_views.extract_basic_history, name='ai-extract-basic-history'),
    path('extract-premium/', views.extract_premium, name='ai-extract-premium'),
    path('extract-premium/history/', history_views.extract_premium_history, name='ai-extract-premium-history'),
    path('extract-enhanced/', views.extract_enhanced, name='ai-extract-enhanced'),
    path('extract-enhanced/history/', history_views.extract_enhanced_history, name='ai-extract-enhanced-history'),
    path('extract-advanced/', views.extract_advanced, name='ai-extract-advanced'),
    path('extract-advanced/history/', history_views.extract_advanced_history, name='ai-extract-advanced-history'),
    path('extract-comprehensive/', views.extract_comprehensive, name='ai-extract-comprehensive'),
    path('extract-comprehensive/history/', history_views.extract_comprehensive_history, name='ai-extract-comprehensive-history'),
    path('seamless/', views.seamless, name='ai-seamless'),
    path('seamless/history/', history_views.seamless_history, name='ai-seamless-history'),
    path('vectorize/', views.vectorize, name='ai-vectorize'),
    path('vectorize/history/', history_views.vectorize_history, name='ai-vectorize-history'),
    path('repaint/', views.repaint, name='ai-repaint'),
    path('repaint/history/', history_views.repaint_history, name='ai-repaint-history'),
    path('prompt-templates/', views.get_prompt_templates, name='ai-prompt-templates'),
    path('admin/prompt-templates/', views.admin_prompt_template_list, name='ai-admin-prompt-templates'),
    path('admin/prompt-templates/<int:pk>/', views.admin_prompt_template_detail, name='ai-admin-prompt-template-detail'),
    path('tasks/<int:task_id>/', views.get_task_status, name='ai-task-status'),
    path('tasks/<int:task_id>/cancel/', views.cancel_task, name='ai-task-cancel'),
    path('tasks/<int:task_id>/delete/', views.delete_task, name='ai-task-delete'),
    path('admin/tasks/', views.admin_task_list, name='ai-admin-task-list'),
    path('files/<str:file_type>/<path:file_path>', views.serve_file, name='ai-serve-file'),
]

