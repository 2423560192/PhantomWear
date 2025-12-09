from django.urls import path
from . import views


urlpatterns = [
    path('list/', views.AdListView.as_view(), name='ad-list'),
    path('<int:pk>/click/', views.AdClickView.as_view(), name='ad-click'),
    path('admin/', views.AdminAdListCreateView.as_view(), name='admin-ad-list'),
    path('admin/<int:pk>/', views.AdminAdDetailView.as_view(), name='admin-ad-detail'),
]

