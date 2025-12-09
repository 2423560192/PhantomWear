"""
用户认证URL路由
"""
from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('email-login/', views.email_login, name='email-login'),
    path('logout/', views.logout, name='logout'),
    path('user-info/', views.user_info, name='user-info'),
    path('send-otp/', views.send_otp, name='send-otp'),
    path('change-password/', views.change_password, name='change-password'),
    path('reset-password/', views.reset_password, name='reset-password'),
    path('refresh-token/', views.refresh_token, name='refresh-token'),
    path('captcha/', views.captcha_image, name='captcha-image'),
]

