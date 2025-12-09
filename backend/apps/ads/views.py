"""
广告相关视图
"""
from django.db.models import F, Q
from django.utils import timezone
from rest_framework import permissions, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import get_object_or_404
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from .models import Ad
from .serializers import AdSerializer, AdAdminSerializer


@extend_schema(
    tags=['广告系统'],
    summary='获取广告列表',
    description='获取前台显示的广告列表，支持按位置筛选，自动记录展示次数',
    parameters=[
        OpenApiParameter('position', OpenApiTypes.STR, description='广告位置筛选'),
        OpenApiParameter('limit', OpenApiTypes.INT, description='返回数量限制（1-20）'),
    ],
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': [
                    {
                        'id': 1,
                        'title': '广告标题',
                        'image_url': 'https://example.com/ad.jpg',
                        'link_url': 'https://example.com',
                        'position': 'banner'
                    }
                ]
            }
        }
    }
)
class AdListView(generics.ListAPIView):
    """
    前台广告列表
    """

    serializer_class = AdSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None

    def get_queryset(self):
        now = timezone.now()
        position = self.request.query_params.get('position')
        queryset = Ad.objects.filter(
            status=Ad.STATUS_ACTIVE,
        ).filter(
            Q(start_time__isnull=True) | Q(start_time__lte=now),
            Q(end_time__isnull=True) | Q(end_time__gte=now),
        )
        if position:
            queryset = queryset.filter(position=position)
        
        # 先排序
        queryset = queryset.order_by('-priority', '-created_at')
        
        # 再应用limit限制
        limit = self.request.query_params.get('limit')
        if limit:
            try:
                limit = max(1, min(int(limit), 20))
                queryset = queryset[:limit]
            except ValueError:
                pass
        return queryset

    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        data = response.data
        if isinstance(data, list):
            ad_ids = [item.get('id') for item in data if isinstance(item, dict)]
        elif isinstance(data, dict):
            ad_ids = [item.get('id') for item in data.get('results', []) if isinstance(item, dict)]
        else:
            ad_ids = []
        if ad_ids:
            Ad.objects.filter(id__in=ad_ids).update(impressions=F('impressions') + 1)
        return response


@extend_schema(
    tags=['广告系统'],
    summary='记录广告点击',
    description='记录广告点击事件，返回广告链接地址',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'link_url': 'https://example.com'
                    }
                }
            }
        },
        404: {'description': '广告不存在'}
    }
)
class AdClickView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, pk):
        ad = get_object_or_404(Ad, pk=pk)
        Ad.objects.filter(pk=pk).update(clicks=F('clicks') + 1, last_click_at=timezone.now())
        return Response(
            {
                'success': True,
                'data': {
                    'link_url': ad.link_url,
                },
            }
        )


@extend_schema(
    tags=['广告管理'],
    summary='广告列表/创建（管理员）',
    description='管理员获取广告列表或创建新广告',
    parameters=[
        OpenApiParameter('position', OpenApiTypes.STR, description='广告位置筛选'),
        OpenApiParameter('status', OpenApiTypes.STR, description='广告状态筛选'),
    ],
    responses={
        200: {'description': '获取成功'},
        201: {'description': '创建成功'}
    }
)
class AdminAdListCreateView(generics.ListCreateAPIView):
    serializer_class = AdAdminSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = Ad.objects.all().order_by('-created_at')

    def get_queryset(self):
        queryset = super().get_queryset()
        position = self.request.query_params.get('position')
        status = self.request.query_params.get('status')
        if position:
            queryset = queryset.filter(position=position)
        if status:
            queryset = queryset.filter(status=status)
        return queryset


@extend_schema(
    tags=['广告管理'],
    summary='广告详情/更新/删除（管理员）',
    description='管理员查看、更新或删除广告',
    responses={
        200: {'description': '获取/更新成功'},
        204: {'description': '删除成功'},
        404: {'description': '广告不存在'}
    }
)
class AdminAdDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AdAdminSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = Ad.objects.all()

