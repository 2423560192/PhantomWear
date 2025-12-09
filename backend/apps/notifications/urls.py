from django.urls import path

from . import views

urlpatterns = [
    # 用户侧：公开系统通知列表
    path('list/', views.SystemNoticeListView.as_view(), name='system-notice-list'),

    # 管理端：通知管理
    path('admin/notices/', views.SystemNoticeAdminListCreateView.as_view(), name='system-notice-admin-list'),
    path('admin/notices/<int:pk>/', views.SystemNoticeAdminDetailView.as_view(), name='system-notice-admin-detail'),
]


