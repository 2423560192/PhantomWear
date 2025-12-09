from django.urls import path
from . import views


urlpatterns = [
    path('purchase/', views.PurchaseWorkView.as_view(), name='work-purchase'),
    path('history/', views.PurchaseHistoryView.as_view(), name='purchase-history'),
    path('status/<int:work_id>/', views.PurchaseStatusView.as_view(), name='purchase-status'),
    path('earnings/', views.CreatorEarningsView.as_view(), name='creator-earnings'),
]


