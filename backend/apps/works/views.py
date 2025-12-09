"""
作品相关API视图
"""
import uuid
import os
from datetime import datetime, timedelta
from pathlib import Path

from django.conf import settings
from django.db.models import Q, F
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import get_object_or_404
from django.http import HttpResponseRedirect, HttpResponseGone, HttpResponseNotFound
from django.urls import reverse
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from .models import Work, WorkLike, WorkFavorite, WorkDownloadToken
from apps.users.models import User
from .serializers import (
    WorkSerializer,
    WorkLikeSerializer,
    WorkFavoriteSerializer,
    WorkLikeRecordSerializer,
    WorkFavoriteRecordSerializer,
    WorkAdminSerializer,
    WorkApproveSerializer,
    WorkRejectSerializer,
    WorkBlockSerializer,
    WorkFavoriteUserSerializer,
    WorkBatchOperationSerializer,
)
from apps.transactions.models import WorkPurchase


def _filter_queryset(request, queryset):
    """根据查询参数过滤作品列表"""
    category = request.query_params.get('category')
    ai_type = request.query_params.get('ai_type')
    featured = request.query_params.get('featured')
    search = request.query_params.get('search')
    price_min = request.query_params.get('price_min')
    price_max = request.query_params.get('price_max')
    ordering = request.query_params.get('ordering', '-created_at')

    if category:
        queryset = queryset.filter(category=category)
    if ai_type:
        queryset = queryset.filter(ai_type=ai_type)
    if featured in ('true', '1'):
        queryset = queryset.filter(is_featured=True)
    if search:
        queryset = queryset.filter(
            Q(title__icontains=search) | Q(description__icontains=search) | Q(tags__icontains=search)
        )
    if price_min is not None:
        queryset = queryset.filter(price__gte=int(price_min))
    if price_max is not None:
        queryset = queryset.filter(price__lte=int(price_max))

    allowed_ordering = {
        'created_at',
        '-created_at',
        'price',
        '-price',
        'likes_count',
        '-likes_count',
        'favorites_count',
        '-favorites_count',
        'purchase_count',
        '-purchase_count',
    }
    if ordering in allowed_ordering:
        queryset = queryset.order_by(ordering)

    return queryset


@extend_schema(
    tags=['作品管理'],
    summary='作品列表/创建',
    description='获取作品列表（支持筛选、搜索、分页）或创建新作品',
    parameters=[
        OpenApiParameter('category', OpenApiTypes.STR, description='分类筛选'),
        OpenApiParameter('ai_type', OpenApiTypes.STR, description='AI类型筛选'),
        OpenApiParameter('featured', OpenApiTypes.BOOL, description='是否精选'),
        OpenApiParameter('search', OpenApiTypes.STR, description='搜索关键词'),
        OpenApiParameter('price_min', OpenApiTypes.INT, description='最低价格'),
        OpenApiParameter('price_max', OpenApiTypes.INT, description='最高价格'),
        OpenApiParameter('ordering', OpenApiTypes.STR, description='排序方式'),
    ],
    responses={
        200: {'description': '获取成功'},
        201: {'description': '创建成功'}
    }
)
class WorkListCreateView(generics.ListCreateAPIView):
    """
    列表/创建作品
    """

    serializer_class = WorkSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return super().get_permissions()

    def get_queryset(self):
        queryset = Work.objects.filter(status=Work.STATUS_APPROVED, is_blocked=False)
        user = self.request.user
        if not user.is_authenticated:
            queryset = queryset.filter(visibility=Work.VISIBILITY_PUBLIC)
        else:
            queryset = queryset.filter(Q(visibility=Work.VISIBILITY_PUBLIC) | Q(user=user))
        return _filter_queryset(self.request, queryset.select_related('user'))

    def perform_create(self, serializer):
        serializer.save()

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        context = {'request': request}
        if page is not None:
            serializer = self.get_serializer(page, many=True, context=context)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True, context=context)
        return Response(serializer.data)


@extend_schema(
    tags=['作品管理'],
    summary='我的作品列表',
    description='获取当前用户的所有作品列表，支持筛选和搜索',
    parameters=[
        OpenApiParameter('category', OpenApiTypes.STR, description='分类筛选'),
        OpenApiParameter('search', OpenApiTypes.STR, description='搜索关键词'),
    ],
    responses={
        200: {'description': '获取成功'}
    }
)
class MyWorkListView(generics.ListAPIView):
    """
    当前用户的作品列表
    """

    serializer_class = WorkSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Work.objects.filter(user=self.request.user)
        return _filter_queryset(self.request, queryset.select_related('user'))

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        context = {'request': request}
        if page is not None:
            serializer = self.get_serializer(page, many=True, context=context)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True, context=context)
        return Response(serializer.data)


@extend_schema(
    tags=['作品管理'],
    summary='作品详情/更新/删除',
    description='获取作品详情、更新作品信息或删除作品（仅作者可更新/删除）',
    responses={
        200: {'description': '获取/更新成功'},
        204: {'description': '删除成功'},
        403: {'description': '无权限'},
        404: {'description': '作品不存在'}
    }
)
class WorkDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    作品详情/更新/删除
    """

    serializer_class = WorkSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return super().get_permissions()

    def get_queryset(self):
        return Work.objects.select_related('user')

    def get_object(self):
        work = super().get_object()
        user = self.request.user
        is_authenticated = user.is_authenticated

        # 非登录用户或非作者只允许查看已审核且公开作品
        if self.request.method == 'GET':
            if work.status != Work.STATUS_APPROVED and (not is_authenticated or work.user != user):
                raise permissions.PermissionDenied('作品尚未发布')
            if work.visibility != Work.VISIBILITY_PUBLIC and (not is_authenticated or work.user != user):
                raise permissions.PermissionDenied('作品不可见')
            if work.is_blocked and not (is_authenticated and (user.is_staff or work.user == user)):
                raise permissions.PermissionDenied('作品已被屏蔽')

        if self.request.method in ('PUT', 'PATCH', 'DELETE'):
            if not is_authenticated or work.user != user:
                raise permissions.PermissionDenied('仅作者可操作作品')

        # 增加浏览量（仅公开访问，非作者）
        if self.request.method == 'GET' and is_authenticated and user != work.user:
            Work.objects.filter(pk=work.pk).update(view_count=F('view_count') + 1)
        elif self.request.method == 'GET' and not is_authenticated:
            # 未登录用户访问已审核公开作品时也增加浏览量
            if work.status == Work.STATUS_APPROVED and work.visibility == Work.VISIBILITY_PUBLIC:
                Work.objects.filter(pk=work.pk).update(view_count=F('view_count') + 1)

        # 标记是否已购买
        if is_authenticated:
            try:
                from apps.transactions.models import WorkPurchase

                work._is_purchased = WorkPurchase.objects.filter(work=work, buyer=user).exists()
            except Exception:
                work._is_purchased = False
        else:
            work._is_purchased = False
        return work

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


@extend_schema(
    tags=['作品互动'],
    summary='点赞/取消点赞',
    description='对作品进行点赞或取消点赞操作',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'action': {
                    'type': 'string',
                    'enum': ['like', 'unlike'],
                    'default': 'like',
                    'description': '操作类型：like（点赞）或unlike（取消点赞）'
                }
            }
        }
    },
    responses={
        200: {
            'description': '操作成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '点赞成功'
                }
            }
        },
        400: {'description': '操作失败，作品未上架或已被屏蔽'}
    }
)
class WorkLikeToggleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        work = get_object_or_404(Work, pk=pk)
        serializer = WorkLikeSerializer(data=request.data or {'action': 'like'})
        serializer.is_valid(raise_exception=True)
        action = serializer.validated_data['action']

        if work.is_blocked:
            return Response({'success': False, 'message': '作品已被屏蔽，无法操作'}, status=status.HTTP_400_BAD_REQUEST)
        if work.status != Work.STATUS_APPROVED:
            return Response({'success': False, 'message': '作品未上架，无法操作'}, status=status.HTTP_400_BAD_REQUEST)

        if action == 'like':
            _, created = WorkLike.objects.get_or_create(work=work, user=request.user)
            if created:
                Work.objects.filter(pk=work.pk).update(likes_count=F('likes_count') + 1)
            message = '点赞成功'
        else:
            deleted, _ = WorkLike.objects.filter(work=work, user=request.user).delete()
            if deleted:
                Work.objects.filter(pk=work.pk, likes_count__gt=0).update(likes_count=F('likes_count') - 1)
            message = '已取消点赞'

        return Response({'success': True, 'message': message})


@extend_schema(
    tags=['作品互动'],
    summary='收藏/取消收藏',
    description='收藏作品或取消收藏',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'action': {
                    'type': 'string',
                    'enum': ['favorite', 'unfavorite'],
                    'default': 'favorite',
                    'description': '操作类型：favorite（收藏）或unfavorite（取消收藏）'
                }
            }
        }
    },
    responses={
        200: {
            'description': '操作成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '收藏成功'
                }
            }
        },
        400: {'description': '操作失败，作品未上架或已被屏蔽'}
    }
)
class WorkFavoriteToggleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        work = get_object_or_404(Work, pk=pk)
        serializer = WorkFavoriteSerializer(data=request.data or {'action': 'favorite'})
        serializer.is_valid(raise_exception=True)
        action = serializer.validated_data['action']

        if work.is_blocked:
            return Response({'success': False, 'message': '作品已被屏蔽，无法操作'}, status=status.HTTP_400_BAD_REQUEST)
        if work.status != Work.STATUS_APPROVED:
            return Response({'success': False, 'message': '作品未上架，无法操作'}, status=status.HTTP_400_BAD_REQUEST)

        if action == 'favorite':
            _, created = WorkFavorite.objects.get_or_create(work=work, user=request.user)
            if created:
                Work.objects.filter(pk=work.pk).update(favorites_count=F('favorites_count') + 1)
            message = '收藏成功'
        else:
            deleted, _ = WorkFavorite.objects.filter(work=work, user=request.user).delete()
            if deleted:
                Work.objects.filter(pk=work.pk, favorites_count__gt=0).update(
                    favorites_count=F('favorites_count') - 1
                )
            message = '已取消收藏'

        return Response({'success': True, 'message': message})


def _user_can_download(user, work):
    if work.is_blocked or work.status != Work.STATUS_APPROVED:
        return False
    if work.visibility != Work.VISIBILITY_PUBLIC and not (
        user.is_authenticated and (user == work.user or user.is_staff)
    ):
        return False
    if not user.is_authenticated:
        return work.is_free and work.visibility == Work.VISIBILITY_PUBLIC
    if user.is_staff or work.user == user:
        return True
    if work.is_free:
        return True
    return WorkPurchase.objects.filter(work=work, buyer=user).exists()


@extend_schema(
    tags=['作品管理'],
    summary='获取下载令牌',
    description='获取作品下载链接的临时令牌，令牌有时效性',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'download_url': 'https://example.com/download/token123',
                        'expires_at': '2024-01-01T12:00:00Z'
                    }
                }
            }
        },
        403: {'description': '无下载权限'}
    }
)
class WorkDownloadTokenView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        work = get_object_or_404(Work, pk=pk)
        if not _user_can_download(request.user, work):
            return Response({'success': False, 'message': '暂无下载权限'}, status=status.HTTP_403_FORBIDDEN)

        WorkDownloadToken.objects.filter(work=work, user=request.user).delete()

        token = uuid.uuid4().hex
        ttl = settings.SECURITY_CONFIG.get('SIGNATURE_TTL', 300)
        expires_at = timezone.now() + timedelta(seconds=ttl)

        WorkDownloadToken.objects.create(
            token=token,
            work=work,
            user=request.user,
            expires_at=expires_at,
        )

        download_url = request.build_absolute_uri(
            reverse('work-download-serve', kwargs={'token': token})
        )

        return Response(
            {
                'success': True,
                'data': {
                    'download_url': download_url,
                    'expires_at': expires_at,
                },
            }
        )


@extend_schema(
    tags=['作品管理'],
    summary='下载作品文件',
    description='使用下载令牌下载作品文件，令牌使用后即失效',
    responses={
        302: {'description': '重定向到文件URL'},
        410: {'description': '下载链接已过期'},
        404: {'description': '文件不存在'}
    },
    exclude=True  # 这是下载接口，不在文档中详细展示
)
class WorkDownloadServeView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, token):
        token_obj = get_object_or_404(WorkDownloadToken, token=token)
        if token_obj.is_expired():
            token_obj.delete()
            return HttpResponseGone('下载链接已过期')
        file_url = token_obj.work.file_url
        token_obj.delete()
        if not file_url:
            return HttpResponseNotFound('文件不存在')
        return HttpResponseRedirect(file_url)

@extend_schema(
    tags=['作品互动'],
    summary='获取作品点赞列表',
    description='获取指定作品的所有点赞用户列表',
    responses={
        200: {'description': '获取成功'},
        403: {'description': '无权限查看'}
    }
)
class WorkLikeListView(generics.ListAPIView):
    serializer_class = WorkLikeRecordSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        work = get_object_or_404(Work.objects.select_related('user'), pk=self.kwargs['pk'])
        user = self.request.user
        if work.status != Work.STATUS_APPROVED and not (user.is_authenticated and (user.is_staff or user == work.user)):
            raise permissions.PermissionDenied('作品未上架')
        if work.is_blocked and not (user.is_authenticated and (user.is_staff or user == work.user)):
            raise permissions.PermissionDenied('作品已被屏蔽')
        return WorkLike.objects.filter(work=work).select_related('user').order_by('-created_at')


@extend_schema(
    tags=['作品互动'],
    summary='获取作品收藏用户列表',
    description='获取指定作品的所有收藏用户列表',
    responses={
        200: {'description': '获取成功'},
        403: {'description': '无权限查看'}
    }
)
class WorkFavoriteUserListView(generics.ListAPIView):
    serializer_class = WorkFavoriteUserSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        work = get_object_or_404(Work.objects.select_related('user'), pk=self.kwargs['pk'])
        user = self.request.user
        if work.status != Work.STATUS_APPROVED and not (user.is_authenticated and (user.is_staff or user == work.user)):
            raise permissions.PermissionDenied('作品未上架')
        if work.is_blocked and not (user.is_authenticated and (user.is_staff or user == work.user)):
            raise permissions.PermissionDenied('作品已被屏蔽')
        return WorkFavorite.objects.filter(work=work).select_related('user').order_by('-created_at')


@extend_schema(
    tags=['作品互动'],
    summary='获取用户收藏列表',
    description='获取指定用户（或当前用户）的收藏作品列表',
    parameters=[
        OpenApiParameter('username', OpenApiTypes.STR, description='用户名（可选，管理员可查看其他用户）'),
    ],
    responses={
        200: {'description': '获取成功'},
        403: {'description': '无权限查看'}
    }
)
class UserFavoriteListView(generics.ListAPIView):
    serializer_class = WorkFavoriteRecordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_target_user(self):
        username = self.request.query_params.get('username')
        if not username:
            return self.request.user
        if username != self.request.user.username and not self.request.user.is_staff:
            raise permissions.PermissionDenied('无权查看该用户的收藏')
        return get_object_or_404(User, username=username)

    def get_queryset(self):
        target_user = self.get_target_user()
        queryset = (
            WorkFavorite.objects.filter(user=target_user)
            .select_related('work', 'work__user')
            .order_by('-created_at')
        )
        return queryset

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


@extend_schema(
    tags=['作品管理（管理员）'],
    summary='作品列表（管理员）',
    description='管理员查看所有作品列表，支持多种筛选条件',
    parameters=[
        OpenApiParameter('status', OpenApiTypes.STR, description='审核状态筛选'),
        OpenApiParameter('blocked', OpenApiTypes.BOOL, description='是否屏蔽'),
        OpenApiParameter('visibility', OpenApiTypes.STR, description='可见性筛选'),
        OpenApiParameter('author', OpenApiTypes.STR, description='作者用户名搜索'),
        OpenApiParameter('search', OpenApiTypes.STR, description='关键词搜索'),
        OpenApiParameter('start_date', OpenApiTypes.DATE, description='开始日期'),
        OpenApiParameter('end_date', OpenApiTypes.DATE, description='结束日期'),
        OpenApiParameter('ordering', OpenApiTypes.STR, description='排序方式'),
    ],
    responses={
        200: {'description': '获取成功'}
    }
)
class AdminWorkListView(generics.ListAPIView):
    serializer_class = WorkAdminSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        queryset = Work.objects.select_related('user', 'reviewer', 'blocked_by')
        status_param = self.request.query_params.get('status')
        blocked = self.request.query_params.get('blocked')
        visibility = self.request.query_params.get('visibility')
        author = self.request.query_params.get('author')
        search = self.request.query_params.get('search')
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        ordering = self.request.query_params.get('ordering', '-created_at')

        valid_status = {Work.STATUS_PENDING, Work.STATUS_APPROVED, Work.STATUS_REJECTED}
        if status_param in valid_status:
            queryset = queryset.filter(status=status_param)

        if blocked in ('true', '1'):
            queryset = queryset.filter(is_blocked=True)
        elif blocked in ('false', '0'):
            queryset = queryset.filter(is_blocked=False)

        if visibility in (Work.VISIBILITY_PUBLIC, Work.VISIBILITY_PRIVATE):
            queryset = queryset.filter(visibility=visibility)

        if author:
            queryset = queryset.filter(user__username__icontains=author)

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(description__icontains=search) | Q(tags__icontains=search)
            )

        def _parse_date(value):
            if not value:
                return None
            try:
                return datetime.fromisoformat(value)
            except ValueError:
                return None

        start_dt = _parse_date(start_date)
        end_dt = _parse_date(end_date)
        if start_dt:
            queryset = queryset.filter(created_at__gte=start_dt)
        if end_dt:
            queryset = queryset.filter(created_at__lte=end_dt)

        allowed_ordering = [
            'created_at',
            '-created_at',
            'updated_at',
            '-updated_at',
            'view_count',
            '-view_count',
            'purchase_count',
            '-purchase_count',
            'likes_count',
            '-likes_count',
        ]
        if ordering in allowed_ordering:
            queryset = queryset.order_by(ordering)
        else:
            queryset = queryset.order_by('-created_at')

        return queryset


@extend_schema(
    tags=['作品管理（管理员）'],
    summary='待审核作品列表',
    description='获取所有待审核的作品列表',
    responses={
        200: {'description': '获取成功'}
    }
)
class AdminPendingWorkListView(AdminWorkListView):
    def get_queryset(self):
        # 直接构建待审核作品查询集，忽略父类的status参数过滤
        queryset = Work.objects.select_related('user', 'reviewer', 'blocked_by')
        queryset = queryset.filter(status=Work.STATUS_PENDING, is_blocked=False)
        
        # 应用其他筛选条件（作者、搜索、日期等）
        blocked = self.request.query_params.get('blocked')
        visibility = self.request.query_params.get('visibility')
        author = self.request.query_params.get('author')
        search = self.request.query_params.get('search')
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        ordering = self.request.query_params.get('ordering', '-created_at')

        # 待审核列表忽略blocked参数（因为已经过滤is_blocked=False）
        if visibility in (Work.VISIBILITY_PUBLIC, Work.VISIBILITY_PRIVATE):
            queryset = queryset.filter(visibility=visibility)

        if author:
            queryset = queryset.filter(user__username__icontains=author)

        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(description__icontains=search) | Q(tags__icontains=search)
            )

        def _parse_date(value):
            if not value:
                return None
            try:
                return datetime.fromisoformat(value)
            except ValueError:
                return None

        start_dt = _parse_date(start_date)
        end_dt = _parse_date(end_date)
        if start_dt:
            queryset = queryset.filter(created_at__gte=start_dt)
        if end_dt:
            queryset = queryset.filter(created_at__lte=end_dt)

        allowed_ordering = [
            'created_at',
            '-created_at',
            'updated_at',
            '-updated_at',
            'view_count',
            '-view_count',
            'purchase_count',
            '-purchase_count',
            'likes_count',
            '-likes_count',
        ]
        if ordering in allowed_ordering:
            queryset = queryset.order_by(ordering)
        else:
            queryset = queryset.order_by('-created_at')

        return queryset


@extend_schema(
    tags=['作品管理（管理员）'],
    summary='审核通过作品',
    description='管理员审核通过作品，作品将上架显示',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'comment': {
                    'type': 'string',
                    'description': '审核备注（可选）'
                }
            }
        }
    },
    responses={
        200: {
            'description': '审核成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '审核通过'
                }
            }
        }
    }
)
class AdminWorkApproveView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        work = get_object_or_404(Work, pk=pk)
        serializer = WorkApproveSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        comment = serializer.validated_data.get('comment', '')

        now = timezone.now()
        work.status = Work.STATUS_APPROVED
        work.review_comment = comment
        work.reject_reason = ''
        work.reviewed_at = now
        work.reviewer = request.user
        work.is_blocked = False
        work.block_reason = ''
        work.blocked_at = None
        work.blocked_by = None
        work.save(
            update_fields=[
                'status',
                'review_comment',
                'reject_reason',
                'reviewed_at',
                'reviewer',
                'is_blocked',
                'block_reason',
                'blocked_at',
                'blocked_by',
                'updated_at',
            ]
        )

        return Response({'success': True, 'message': '审核通过'})


@extend_schema(
    tags=['作品管理（管理员）'],
    summary='拒绝作品',
    description='管理员拒绝作品审核，需要提供拒绝原因',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'reason': {
                    'type': 'string',
                    'description': '拒绝原因'
                }
            },
            'required': ['reason']
        }
    },
    responses={
        200: {
            'description': '拒绝成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '已拒绝作品'
                }
            }
        }
    }
)
class AdminWorkRejectView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        work = get_object_or_404(Work, pk=pk)
        serializer = WorkRejectSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        reason = serializer.validated_data['reason']

        now = timezone.now()
        work.status = Work.STATUS_REJECTED
        work.reject_reason = reason
        work.review_comment = ''
        work.reviewed_at = now
        work.reviewer = request.user
        work.save(
            update_fields=[
                'status',
                'reject_reason',
                'review_comment',
                'reviewed_at',
                'reviewer',
                'updated_at',
            ]
        )

        return Response({'success': True, 'message': '已拒绝作品'})


@extend_schema(
    tags=['作品管理（管理员）'],
    summary='屏蔽/取消屏蔽作品',
    description='管理员屏蔽或取消屏蔽作品',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'action': {
                    'type': 'string',
                    'enum': ['block', 'unblock'],
                    'default': 'block',
                    'description': '操作类型：block（屏蔽）或unblock（取消屏蔽）'
                },
                'reason': {
                    'type': 'string',
                    'description': '屏蔽原因（屏蔽时必填）'
                }
            },
            'required': ['action']
        }
    },
    responses={
        200: {
            'description': '操作成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '作品已屏蔽'
                }
            }
        }
    }
)
class AdminWorkBlockView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        work = get_object_or_404(Work, pk=pk)
        serializer = WorkBlockSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)

        action = serializer.validated_data.get('action', 'block')
        reason = serializer.validated_data.get('reason', '')
        now = timezone.now()

        if action == 'block':
            work.is_blocked = True
            work.block_reason = reason
            work.blocked_at = now
            work.blocked_by = request.user
            message = '作品已屏蔽'
        else:
            work.is_blocked = False
            work.block_reason = ''
            work.blocked_at = None
            work.blocked_by = None
            message = '作品已取消屏蔽'

        work.save(
            update_fields=[
                'is_blocked',
                'block_reason',
                'blocked_at',
                'blocked_by',
                'updated_at',
            ]
        )

        return Response({'success': True, 'message': message})


@extend_schema(
    tags=['作品管理（管理员）'],
    summary='删除作品',
    description='管理员删除作品',
    responses={
        200: {
            'description': '删除成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '作品已删除'
                }
            }
        }
    }
)
class AdminWorkDeleteView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def delete(self, request, pk):
        work = get_object_or_404(Work, pk=pk)
        work.delete()
        return Response({'success': True, 'message': '作品已删除'})


@extend_schema(
    tags=['作品管理（管理员）'],
    summary='设置/取消精选',
    description='管理员设置或取消作品精选状态',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'is_featured': {
                    'type': 'boolean',
                    'description': '是否设置为精选'
                }
            },
            'required': ['is_featured']
        }
    },
    responses={
        200: {
            'description': '操作成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '已设置为精选'
                }
            }
        }
    }
)
class AdminWorkSetFeaturedView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        work = get_object_or_404(Work, pk=pk)
        is_featured = request.data.get('is_featured', False)
        work.is_featured = bool(is_featured)
        work.save(update_fields=['is_featured', 'updated_at'])
        message = '已设置为精选' if is_featured else '已取消精选'
        return Response({'success': True, 'message': message})


@extend_schema(
    tags=['作品管理（管理员）'],
    summary='批量操作作品',
    description='管理员批量操作作品（删除、审核、屏蔽、设置精选等）',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'work_ids': {
                    'type': 'array',
                    'items': {'type': 'integer'},
                    'description': '作品ID列表'
                },
                'action': {
                    'type': 'string',
                    'enum': ['delete', 'approve', 'reject', 'block', 'unblock', 'set_featured', 'unset_featured'],
                    'description': '操作类型'
                },
                'reason': {
                    'type': 'string',
                    'description': '操作原因（审核拒绝、屏蔽时必填）'
                },
                'comment': {
                    'type': 'string',
                    'description': '审核备注（可选）'
                }
            },
            'required': ['work_ids', 'action']
        }
    },
    responses={
        200: {
            'description': '操作成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '批量操作完成',
                    'success_count': 5,
                    'failed_count': 0
                }
            }
        }
    }
)
class AdminWorkBatchOperationView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        serializer = WorkBatchOperationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        work_ids = serializer.validated_data['work_ids']
        action = serializer.validated_data['action']
        reason = serializer.validated_data.get('reason', '')
        comment = serializer.validated_data.get('comment', '')
        
        # 获取作品
        works = Work.objects.filter(id__in=work_ids)
        if not works.exists():
            return Response(
                {'success': False, 'message': '未找到指定的作品'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        success_count = 0
        failed_count = 0
        now = timezone.now()
        
        for work in works:
            try:
                if action == 'delete':
                    work.delete()
                    success_count += 1
                    
                elif action == 'approve':
                    work.status = Work.STATUS_APPROVED
                    work.review_comment = comment
                    work.reject_reason = ''
                    work.reviewed_at = now
                    work.reviewer = request.user
                    work.is_blocked = False
                    work.block_reason = ''
                    work.blocked_at = None
                    work.blocked_by = None
                    work.save(update_fields=[
                        'status', 'review_comment', 'reject_reason', 'reviewed_at',
                        'reviewer', 'is_blocked', 'block_reason', 'blocked_at',
                        'blocked_by', 'updated_at'
                    ])
                    success_count += 1
                    
                elif action == 'reject':
                    if not reason:
                        failed_count += 1
                        continue
                    work.status = Work.STATUS_REJECTED
                    work.reject_reason = reason
                    work.review_comment = comment
                    work.reviewed_at = now
                    work.reviewer = request.user
                    work.save(update_fields=[
                        'status', 'reject_reason', 'review_comment',
                        'reviewed_at', 'reviewer', 'updated_at'
                    ])
                    success_count += 1
                    
                elif action == 'block':
                    if not reason:
                        failed_count += 1
                        continue
                    work.is_blocked = True
                    work.block_reason = reason
                    work.blocked_at = now
                    work.blocked_by = request.user
                    work.save(update_fields=[
                        'is_blocked', 'block_reason', 'blocked_at',
                        'blocked_by', 'updated_at'
                    ])
                    success_count += 1
                    
                elif action == 'unblock':
                    work.is_blocked = False
                    work.block_reason = ''
                    work.blocked_at = None
                    work.blocked_by = None
                    work.save(update_fields=[
                        'is_blocked', 'block_reason', 'blocked_at',
                        'blocked_by', 'updated_at'
                    ])
                    success_count += 1
                    
                elif action == 'set_featured':
                    work.is_featured = True
                    work.save(update_fields=['is_featured', 'updated_at'])
                    success_count += 1
                    
                elif action == 'unset_featured':
                    work.is_featured = False
                    work.save(update_fields=['is_featured', 'updated_at'])
                    success_count += 1
                    
            except Exception as e:
                failed_count += 1
                continue
        
        action_names = {
            'delete': '删除',
            'approve': '审核通过',
            'reject': '审核拒绝',
            'block': '屏蔽',
            'unblock': '取消屏蔽',
            'set_featured': '设置精选',
            'unset_featured': '取消精选'
        }
        
        message = f'批量{action_names.get(action, action)}完成：成功 {success_count} 个，失败 {failed_count} 个'
        
        return Response({
            'success': True,
            'message': message,
            'success_count': success_count,
            'failed_count': failed_count
        })


@extend_schema(
    tags=['作品管理'],
    summary='上传作品图片',
    description='上传作品图片文件，返回可访问的URL',
    request={
        'multipart/form-data': {
            'type': 'object',
            'properties': {
                'image': {
                    'type': 'string',
                    'format': 'binary',
                    'description': '图片文件'
                }
            },
            'required': ['image']
        }
    },
    responses={
        200: {
            'description': '上传成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '上传成功',
                    'data': {
                        'url': 'http://example.com/media/works/2024/01/01/image.jpg'
                    }
                }
            }
        },
        400: {'description': '上传失败，文件格式不支持或文件过大'}
    }
)
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def upload_work_image(request):
    """
    上传作品图片
    POST /api/works/upload-image/
    """
    if 'image' not in request.FILES:
        return Response({
            'success': False,
            'message': '请选择图片文件'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    image_file = request.FILES['image']
    
    # 验证文件类型
    allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp']
    if image_file.content_type not in allowed_types:
        return Response({
            'success': False,
            'message': '不支持的图片格式，仅支持 JPG、PNG、GIF、WEBP'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 验证文件大小（最大10MB）
    max_size = 10 * 1024 * 1024  # 10MB
    if image_file.size > max_size:
        return Response({
            'success': False,
            'message': '图片文件过大，最大支持10MB'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # 创建保存目录
    media_root = Path(settings.MEDIA_ROOT)
    works_dir = media_root / 'works' / datetime.now().strftime('%Y/%m')
    works_dir.mkdir(parents=True, exist_ok=True)
    
    # 生成唯一文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    file_ext = os.path.splitext(image_file.name)[1] or '.jpg'
    safe_filename = f'{timestamp}_{uuid.uuid4().hex[:8]}{file_ext}'
    file_path = works_dir / safe_filename
    
    # 保存文件
    try:
        with open(file_path, 'wb') as f:
            for chunk in image_file.chunks():
                f.write(chunk)
        
        # 生成完整URL
        relative_path = file_path.relative_to(media_root)
        relative_url = f"{settings.MEDIA_URL}{str(relative_path).replace(os.sep, '/')}"
        
        # 构建完整URL（包含协议和域名）
        request_scheme = request.scheme  # http 或 https
        request_host = request.get_host()  # 域名和端口
        full_url = f"{request_scheme}://{request_host}{relative_url}"
        
        return Response({
            'success': True,
            'message': '上传成功',
            'data': {
                'url': full_url
            }
        })
    except Exception as e:
        return Response({
            'success': False,
            'message': f'保存文件失败: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

