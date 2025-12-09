"""
积分系统URL路由
"""
from django.urls import path
from . import views

urlpatterns = [
    path('history/', views.history, name='score-history'),
    path('summary/', views.summary, name='score-summary'),
    path('details/', views.details, name='score-details'),
    path('deduct/', views.deduct, name='score-deduct'),
    path('add/', views.add, name='score-add'),
]

