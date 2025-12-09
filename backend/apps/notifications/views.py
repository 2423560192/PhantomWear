"""
系统通知视图
"""
from rest_framework import generics, permissions
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from .models import SystemNotice
from .serializers import SystemNoticeSerializer, SystemNoticeAdminSerializer


@extend_schema(
    tags=['系统通知'],
    summary='系统通知列表',
    description='获取对所有用户可见的系统通知列表（只返回启用的通知，按置顶和时间排序）',
)
class SystemNoticeListView(generics.ListAPIView):
    serializer_class = SystemNoticeSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None

    def get_queryset(self):
        limit = self.request.query_params.get('limit')
        qs = SystemNotice.objects.filter(is_active=True).order_by('-is_pinned', '-created_at')
        if limit:
            try:
                limit = max(1, min(int(limit), 100))
            except ValueError:
                limit = None
        return qs[:limit] if limit else qs


@extend_schema(
    tags=['系统通知-管理'],
    summary='系统通知列表（管理端）',
    description='管理员查看和管理全部系统通知',
)
class SystemNoticeAdminListCreateView(generics.ListCreateAPIView):
    queryset = SystemNotice.objects.all().order_by('-is_pinned', '-created_at')
    serializer_class = SystemNoticeAdminSerializer
    permission_classes = [permissions.IsAdminUser]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({'success': True, 'data': serializer.data})

    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        return Response({'success': True, 'data': response.data})


@extend_schema(
    tags=['系统通知-管理'],
    summary='系统通知详情/更新/删除（管理端）',
    description='管理员更新或删除系统通知',
)
class SystemNoticeAdminDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SystemNotice.objects.all()
    serializer_class = SystemNoticeAdminSerializer
    permission_classes = [permissions.IsAdminUser]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({'success': True, 'data': serializer.data})

    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        return Response({'success': True, 'data': response.data})

    def destroy(self, request, *args, **kwargs):
        super().destroy(request, *args, **kwargs)
        return Response({'success': True, 'message': '已删除'})


