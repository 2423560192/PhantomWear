"""
管理员URL路由
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'users', views.AdminUserViewSet, basename='admin-user')
router.register(r'works', views.AdminWorkViewSet, basename='admin-work')
router.register(r'ads', views.AdminAdViewSet, basename='admin-ad')
router.register(r'packages', views.AdminRechargePackageViewSet, basename='admin-package')

urlpatterns = [
    path('', include(router.urls)),
    path('stats/', views.admin_stats, name='admin-stats'),
    path('score-audits/', views.admin_score_audits, name='admin-score-audits'),
    path('transactions/', views.admin_transactions, name='admin-transactions'),
    path('upload-image/', views.upload_image, name='admin-upload-image'),
    # 聊天室管理
    path('chat/rooms/', views.admin_chat_rooms, name='admin-chat-rooms'),
    path('chat/rooms/<int:room_id>/toggle/', views.admin_toggle_room_status, name='admin-toggle-room-status'),
    path('chat/rooms/<int:room_id>/messages/', views.admin_room_messages, name='admin-room-messages'),
    path('chat/messages/', views.admin_chat_messages, name='admin-chat-messages'),
    path('chat/messages/<int:message_id>/', views.admin_delete_message, name='admin-delete-message'),
    path('chat/mutes/', views.admin_chat_mutes, name='admin-chat-mutes'),
    path('chat/mute/', views.admin_mute_user, name='admin-mute-user'),
    path('chat/mutes/<int:mute_id>/unmute/', views.admin_unmute_user, name='admin-unmute-user'),
    path('chat/stats/', views.admin_chat_stats, name='admin-chat-stats'),
    path('chat/users/search/', views.admin_search_user, name='admin-search-user'),
    path('chat/forbidden-words/', views.admin_chat_forbidden_words, name='admin-chat-forbidden-words'),
    path('chat/forbidden-words/<int:pk>/', views.admin_chat_forbidden_word_detail, name='admin-chat-forbidden-word-detail'),
]

