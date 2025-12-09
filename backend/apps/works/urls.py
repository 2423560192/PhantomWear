from django.urls import path
from . import views


urlpatterns = [
    path('', views.WorkListCreateView.as_view(), name='work-list'),
    path('mine/', views.MyWorkListView.as_view(), name='work-mine'),
    path('<int:pk>/', views.WorkDetailView.as_view(), name='work-detail'),
    path('<int:pk>/like/', views.WorkLikeToggleView.as_view(), name='work-like'),
    path('<int:pk>/favorite/', views.WorkFavoriteToggleView.as_view(), name='work-favorite'),
    path('<int:pk>/likes/', views.WorkLikeListView.as_view(), name='work-like-list'),
    path('<int:pk>/favorites/', views.WorkFavoriteUserListView.as_view(), name='work-favorite-user-list'),
    path('favorites/', views.UserFavoriteListView.as_view(), name='user-favorite-list'),
    path('<int:pk>/download/', views.WorkDownloadTokenView.as_view(), name='work-download'),
    path('download/<str:token>/', views.WorkDownloadServeView.as_view(), name='work-download-serve'),
    path('admin/works/', views.AdminWorkListView.as_view(), name='admin-work-list'),
    path('admin/works/pending/', views.AdminPendingWorkListView.as_view(), name='admin-work-pending'),
    path('admin/works/<int:pk>/approve/', views.AdminWorkApproveView.as_view(), name='admin-work-approve'),
    path('admin/works/<int:pk>/reject/', views.AdminWorkRejectView.as_view(), name='admin-work-reject'),
    path('admin/works/<int:pk>/block/', views.AdminWorkBlockView.as_view(), name='admin-work-block'),
    path('admin/works/<int:pk>/delete/', views.AdminWorkDeleteView.as_view(), name='admin-work-delete'),
    path('admin/works/<int:pk>/set_featured/', views.AdminWorkSetFeaturedView.as_view(), name='admin-work-set-featured'),
    path('admin/works/batch/', views.AdminWorkBatchOperationView.as_view(), name='admin-work-batch'),
    path('upload-image/', views.upload_work_image, name='work-upload-image'),
]


