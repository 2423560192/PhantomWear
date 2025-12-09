"""
支付系统URL路由
"""
from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_payment, name='payment-create'),
    path('notify/', views.payment_notify, name='payment-notify'),
    path('status/<str:order_id>/', views.payment_status, name='payment-status'),
    path('packages/', views.packages, name='payment-packages'),
]

