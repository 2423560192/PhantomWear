"""
管理员视图
"""
from rest_framework import status, viewsets
from rest_framework.decorators import api_view, action, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Count, Sum
from django.utils import timezone
from django.db import transaction
from django.conf import settings
from pathlib import Path
import os
from datetime import datetime
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from .permissions import IsAdminUser
from .serializers import (
    AdminUserSerializer,
    AdminUserDetailSerializer,
    AdminUserUpdateSerializer,
    AdminWorkSerializer,
    AdminWorkReviewSerializer,
    AdminWorkBlockSerializer,
    AdminAdSerializer,
    AdminScoreAuditSerializer,
    AdminWorkPurchaseSerializer,
    AdminStatsSerializer,
    AdminRechargePackageSerializer,
    AdminChatRoomSerializer,
    AdminChatMessageSerializer,
    AdminChatMuteSerializer,
    AdminChatMuteCreateSerializer,
    AdminChatForbiddenWordSerializer,
)
from apps.users.models import User
from apps.works.models import Work
from apps.ads.models import Ad
from apps.scores.models import ScoreAudit
from apps.transactions.models import WorkPurchase
from apps.payments.models import RechargePackage
from apps.chat.models import ChatRoom, ChatMessage, ChatMute, ChatForbiddenWord
from apps.chat.utils import invalidate_forbidden_words_cache
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


class AdminUserViewSet(viewsets.ModelViewSet):
    """
    管理员用户管理视图集
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset = User.objects.all()
    serializer_class = AdminUserSerializer
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return AdminUserDetailSerializer
        elif self.action in ['update', 'partial_update']:
            return AdminUserUpdateSerializer
        return AdminUserSerializer
    
    def get_queryset(self):
        queryset = User.objects.all()
        
        # 搜索过滤
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search) |
                Q(phone__icontains=search) |
                Q(email__icontains=search)
            )
        
        # 状态过滤
        is_active = self.request.query_params.get('is_active', None)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        is_staff = self.request.query_params.get('is_staff', None)
        if is_staff is not None:
            queryset = queryset.filter(is_staff=is_staff.lower() == 'true')
        
        return queryset.order_by('-created_at')
    
    @extend_schema(
        summary='获取用户列表',
        description='获取用户列表，支持搜索和过滤',
        parameters=[
            OpenApiParameter('search', OpenApiTypes.STR, description='搜索关键词（用户名/手机号/邮箱）'),
            OpenApiParameter('is_active', OpenApiTypes.BOOL, description='是否激活'),
            OpenApiParameter('is_staff', OpenApiTypes.BOOL, description='是否管理员'),
        ]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @extend_schema(
        summary='获取用户详情',
        description='获取用户详细信息，包括作品数量和总收益'
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @extend_schema(
        summary='更新用户信息',
        description='更新用户信息（激活状态、管理员权限、积分等）'
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    
    @extend_schema(
        summary='部分更新用户信息',
        description='部分更新用户信息'
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    
    @action(detail=True, methods=['post'])
    @extend_schema(
        summary='设置/取消管理员',
        description='设置或取消用户的管理员权限',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'is_staff': {'type': 'boolean', 'description': '是否设置为管理员'}
                },
                'required': ['is_staff']
            }
        }
    )
    def set_staff(self, request, pk=None):
        """设置/取消管理员"""
        user = self.get_object()
        is_staff = request.data.get('is_staff', False)
        
        # 只有超级管理员才能设置管理员
        if not request.user.is_superuser:
            return Response({
                'success': False,
                'message': '只有超级管理员才能设置管理员权限'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # 不能取消自己的管理员权限
        if user == request.user and not is_staff:
            return Response({
                'success': False,
                'message': '不能取消自己的管理员权限'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user.is_staff = is_staff
        user.save()
        
        return Response({
            'success': True,
            'message': f'已{"设置" if is_staff else "取消"}管理员权限',
            'data': AdminUserSerializer(user).data
        })
    
    @action(detail=True, methods=['post'])
    @extend_schema(
        summary='调整用户积分',
        description='调整用户积分余额',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'delta': {'type': 'integer', 'description': '积分变动量（正数为增加，负数为减少）'},
                    'reason': {'type': 'string', 'description': '调整原因'}
                },
                'required': ['delta']
            }
        }
    )
    def adjust_score(self, request, pk=None):
        """调整用户积分"""
        user = self.get_object()
        delta = request.data.get('delta')
        reason = request.data.get('reason', '管理员手动调整')
        
        if delta is None:
            return Response({
                'success': False,
                'message': '缺少积分变动量'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            delta = int(delta)
        except (ValueError, TypeError):
            return Response({
                'success': False,
                'message': '积分变动量必须是整数'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        before_score = user.count
        after_score = before_score + delta
        
        if after_score < 0:
            return Response({
                'success': False,
                'message': '积分余额不能为负数'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        with transaction.atomic():
            user.count = after_score
            user.save()
            
            # 记录积分审计
            ScoreAudit.create_audit(
                username=user.username,
                feature='MANUAL_ADD',
                delta=delta,
                before_score=before_score,
                after_score=after_score,
                extra={'reason': reason, 'admin': request.user.username}
            )
        
        return Response({
            'success': True,
            'message': '积分调整成功',
            'data': {
                'before_score': before_score,
                'after_score': after_score,
                'delta': delta
            }
        })


class AdminWorkViewSet(viewsets.ReadOnlyModelViewSet):
    """
    管理员作品管理视图集
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset = Work.objects.select_related('user', 'reviewer', 'blocked_by').all()
    serializer_class = AdminWorkSerializer
    
    def get_queryset(self):
        queryset = Work.objects.select_related('user', 'reviewer', 'blocked_by').all()
        
        # 搜索过滤
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(description__icontains=search) |
                Q(user__username__icontains=search)
            )
        
        # 状态过滤
        status_filter = self.request.query_params.get('status', None)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # 是否屏蔽
        is_blocked = self.request.query_params.get('is_blocked', None)
        if is_blocked is not None:
            queryset = queryset.filter(is_blocked=is_blocked.lower() == 'true')
        
        # 是否精选
        is_featured = self.request.query_params.get('is_featured', None)
        if is_featured is not None:
            queryset = queryset.filter(is_featured=is_featured.lower() == 'true')
        
        return queryset.order_by('-created_at')
    
    @extend_schema(
        summary='获取作品列表',
        description='获取作品列表，支持搜索和过滤',
        parameters=[
            OpenApiParameter('search', OpenApiTypes.STR, description='搜索关键词'),
            OpenApiParameter('status', OpenApiTypes.STR, description='审核状态（pending/approved/rejected）'),
            OpenApiParameter('is_blocked', OpenApiTypes.BOOL, description='是否屏蔽'),
            OpenApiParameter('is_featured', OpenApiTypes.BOOL, description='是否精选'),
        ]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @action(detail=True, methods=['post'])
    @extend_schema(
        summary='审核作品',
        description='审核作品（通过或拒绝）',
        request=AdminWorkReviewSerializer
    )
    def review(self, request, pk=None):
        """审核作品"""
        work = self.get_object()
        serializer = AdminWorkReviewSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response({
                'success': False,
                'message': '审核失败',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        status_value = serializer.validated_data['status']
        review_comment = serializer.validated_data.get('review_comment', '')
        reject_reason = serializer.validated_data.get('reject_reason', '')
        
        work.status = status_value
        work.review_comment = review_comment
        if status_value == 'rejected':
            work.reject_reason = reject_reason
        work.reviewed_at = timezone.now()
        work.reviewer = request.user
        work.save()
        
        return Response({
            'success': True,
            'message': '审核成功',
            'data': AdminWorkSerializer(work).data
        })
    
    @action(detail=True, methods=['post'])
    @extend_schema(
        summary='屏蔽/取消屏蔽作品',
        description='屏蔽或取消屏蔽作品',
        request=AdminWorkBlockSerializer
    )
    def block(self, request, pk=None):
        """屏蔽/取消屏蔽作品"""
        work = self.get_object()
        serializer = AdminWorkBlockSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response({
                'success': False,
                'message': '操作失败',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        is_blocked = serializer.validated_data['is_blocked']
        block_reason = serializer.validated_data.get('block_reason', '')
        
        work.is_blocked = is_blocked
        if is_blocked:
            work.block_reason = block_reason
            work.blocked_at = timezone.now()
            work.blocked_by = request.user
        else:
            work.block_reason = ''
            work.blocked_at = None
            work.blocked_by = None
        work.save()
        
        return Response({
            'success': True,
            'message': f'已{"屏蔽" if is_blocked else "取消屏蔽"}作品',
            'data': AdminWorkSerializer(work).data
        })
    
    @action(detail=True, methods=['post'])
    @extend_schema(
        summary='设置/取消精选',
        description='设置或取消作品精选状态',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'is_featured': {'type': 'boolean', 'description': '是否精选'}
                },
                'required': ['is_featured']
            }
        }
    )
    def set_featured(self, request, pk=None):
        """设置/取消精选"""
        work = self.get_object()
        is_featured = request.data.get('is_featured', False)
        
        work.is_featured = is_featured
        work.save()
        
        return Response({
            'success': True,
            'message': f'已{"设置" if is_featured else "取消"}精选',
            'data': AdminWorkSerializer(work).data
        })


class AdminAdViewSet(viewsets.ModelViewSet):
    """
    管理员广告管理视图集
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset = Ad.objects.all()
    serializer_class = AdminAdSerializer
    
    def get_queryset(self):
        queryset = Ad.objects.all()
        
        # 位置过滤
        position = self.request.query_params.get('position', None)
        if position:
            queryset = queryset.filter(position=position)
        
        # 状态过滤
        status_filter = self.request.query_params.get('status', None)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        return queryset.order_by('-priority', '-created_at')
    
    @extend_schema(
        summary='获取广告列表',
        description='获取广告列表，支持过滤',
        parameters=[
            OpenApiParameter('position', OpenApiTypes.STR, description='广告位置'),
            OpenApiParameter('status', OpenApiTypes.STR, description='广告状态（draft/active/paused）'),
        ]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @action(detail=True, methods=['post'])
    @extend_schema(
        summary='上线/下线广告',
        description='上线或下线广告',
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'status': {'type': 'string', 'enum': ['active', 'paused'], 'description': '状态'}
                },
                'required': ['status']
            }
        }
    )
    def toggle_status(self, request, pk=None):
        """上线/下线广告"""
        ad = self.get_object()
        status_value = request.data.get('status')
        
        if status_value not in ['active', 'paused']:
            return Response({
                'success': False,
                'message': '状态值无效'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        ad.status = status_value
        ad.save()
        
        return Response({
            'success': True,
            'message': f'广告已{"上线" if status_value == "active" else "下线"}',
            'data': AdminAdSerializer(ad).data
        })


class AdminRechargePackageViewSet(viewsets.ModelViewSet):
    """
    管理员充值套餐管理视图集
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset = RechargePackage.objects.all()
    serializer_class = AdminRechargePackageSerializer
    lookup_field = 'package_id'
    
    def get_queryset(self):
        queryset = RechargePackage.objects.all()
        
        # 是否启用过滤
        is_active = self.request.query_params.get('is_active', None)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        return queryset.order_by('sort_order', 'price')
    
    @extend_schema(
        summary='获取套餐列表',
        description='获取充值套餐列表，支持过滤',
        parameters=[
            OpenApiParameter('is_active', OpenApiTypes.BOOL, description='是否启用'),
        ]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @extend_schema(
        summary='创建套餐',
        description='创建新的充值套餐'
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    
    @extend_schema(
        summary='更新套餐',
        description='更新充值套餐信息'
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    
    @extend_schema(
        summary='删除套餐',
        description='删除充值套餐'
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员'],
    summary='获取统计数据',
    description='获取平台统计数据（用户、作品、交易等）'
)
def admin_stats(request):
    """
    获取统计数据
    GET /api/admin/stats/
    """
    
    # 用户统计
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    admin_users = User.objects.filter(is_staff=True).count()
    
    # 作品统计
    total_works = Work.objects.count()
    pending_works = Work.objects.filter(status=Work.STATUS_PENDING).count()
    approved_works = Work.objects.filter(status=Work.STATUS_APPROVED).count()
    blocked_works = Work.objects.filter(is_blocked=True).count()
    
    # 广告统计
    total_ads = Ad.objects.count()
    active_ads = Ad.objects.filter(status=Ad.STATUS_ACTIVE).count()
    
    # 交易统计
    total_transactions = WorkPurchase.objects.count()
    total_revenue = WorkPurchase.objects.filter(
        status=WorkPurchase.STATUS_COMPLETED
    ).aggregate(
        total=Sum('platform_share')
    )['total'] or 0
    
    data = {
        'total_users': total_users,
        'active_users': active_users,
        'admin_users': admin_users,
        'total_works': total_works,
        'pending_works': pending_works,
        'approved_works': approved_works,
        'blocked_works': blocked_works,
        'total_ads': total_ads,
        'active_ads': active_ads,
        'total_transactions': total_transactions,
        'total_revenue': total_revenue,
    }
    
    serializer = AdminStatsSerializer(data)
    return Response({
        'success': True,
        'data': serializer.data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员'],
    summary='获取积分审计记录',
    description='获取积分审计记录列表',
    parameters=[
        OpenApiParameter('username', OpenApiTypes.STR, description='用户名（可选）'),
        OpenApiParameter('feature', OpenApiTypes.STR, description='功能类型（可选）'),
        OpenApiParameter('limit', OpenApiTypes.INT, description='返回数量限制', default=100),
    ]
)
def admin_score_audits(request):
    """
    获取积分审计记录
    GET /api/admin/score-audits/
    """
    
    queryset = ScoreAudit.objects.all()
    
    # 用户名过滤
    username = request.query_params.get('username', None)
    if username:
        queryset = queryset.filter(username=username)
    
    # 功能类型过滤
    feature = request.query_params.get('feature', None)
    if feature:
        queryset = queryset.filter(feature=feature)
    
    # 限制数量
    limit = int(request.query_params.get('limit', 100))
    queryset = queryset[:limit]
    
    serializer = AdminScoreAuditSerializer(queryset, many=True)
    return Response({
        'success': True,
        'data': serializer.data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员'],
    summary='获取交易记录',
    description='获取作品购买记录列表',
    parameters=[
        OpenApiParameter('buyer', OpenApiTypes.STR, description='购买者用户名（可选）'),
        OpenApiParameter('creator', OpenApiTypes.STR, description='创作者用户名（可选）'),
        OpenApiParameter('status', OpenApiTypes.STR, description='交易状态（可选）'),
        OpenApiParameter('limit', OpenApiTypes.INT, description='返回数量限制', default=100),
    ]
)
def admin_transactions(request):
    """
    获取交易记录
    GET /api/admin/transactions/
    """
    
    queryset = WorkPurchase.objects.select_related('work', 'buyer', 'creator').all()
    
    # 购买者过滤
    buyer = request.query_params.get('buyer', None)
    if buyer:
        queryset = queryset.filter(buyer__username=buyer)
    
    # 创作者过滤
    creator = request.query_params.get('creator', None)
    if creator:
        queryset = queryset.filter(creator__username=creator)
    
    # 状态过滤
    status_filter = request.query_params.get('status', None)
    if status_filter:
        queryset = queryset.filter(status=status_filter)
    
    # 限制数量
    limit = int(request.query_params.get('limit', 100))
    queryset = queryset[:limit]
    
    serializer = AdminWorkPurchaseSerializer(queryset, many=True)
    return Response({
        'success': True,
        'data': serializer.data
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员'],
    summary='上传图片',
    description='上传图片文件，返回可访问的URL',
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
                        'url': '/media/ads/2024/01/01/image.jpg'
                    }
                }
            }
        },
        400: {'description': '上传失败，文件格式不支持或文件过大'}
    }
)
def upload_image(request):
    """
    上传图片
    POST /api/admin/upload-image/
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
    ads_dir = media_root / 'ads' / datetime.now().strftime('%Y/%m')
    ads_dir.mkdir(parents=True, exist_ok=True)
    
    # 生成唯一文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    file_ext = os.path.splitext(image_file.name)[1] or '.jpg'
    filename = f'{timestamp}_{image_file.name}'
    file_path = ads_dir / filename
    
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


# ==================== 聊天室管理 ====================

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员-聊天室'],
    summary='获取聊天室列表',
    description='获取所有聊天室列表（包括非活跃的）',
)
def admin_chat_rooms(request):
    """
    获取聊天室列表
    GET /api/admin/chat/rooms/
    """
    queryset = ChatRoom.objects.all().order_by('-created_at')
    serializer = AdminChatRoomSerializer(queryset, many=True)
    return Response({
        'success': True,
        'data': serializer.data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员-聊天室'],
    summary='获取聊天室实时消息',
    description='获取指定聊天室的实时消息列表',
    parameters=[
        OpenApiParameter('room_id', OpenApiTypes.INT, description='聊天室ID', required=True),
        OpenApiParameter('limit', OpenApiTypes.INT, description='返回消息数量限制', default=100),
    ]
)
def admin_chat_messages(request):
    """
    获取聊天室实时消息
    GET /api/admin/chat/messages/?room_id=1&limit=100
    """
    room_id = request.query_params.get('room_id')
    if not room_id:
        return Response({
            'success': False,
            'message': '缺少room_id参数'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        room = ChatRoom.objects.get(id=room_id)
    except ChatRoom.DoesNotExist:
        return Response({
            'success': False,
            'message': '聊天室不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    
    queryset = room.messages.select_related('user', 'room').order_by('-created_at')
    
    limit = request.query_params.get('limit', 100)
    try:
        limit = max(1, min(int(limit), 500))
    except ValueError:
        limit = 100
    
    queryset = queryset[:limit]
    serializer = AdminChatMessageSerializer(queryset, many=True)
    return Response({
        'success': True,
        'data': serializer.data
    })


@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员-聊天室'],
    summary='删除聊天消息',
    description='删除指定的聊天消息',
)
def admin_delete_message(request, message_id):
    """
    删除聊天消息
    DELETE /api/admin/chat/messages/{message_id}/
    """
    try:
        message = ChatMessage.objects.get(id=message_id)
        room_id = message.room_id
        message.delete()
        
        # 通过WebSocket通知所有用户消息已删除
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f'chat_{room_id}',
            {
                'type': 'message_deleted',
                'message_id': message_id,
            },
        )
        
        return Response({
            'success': True,
            'message': '消息已删除'
        })
    except ChatMessage.DoesNotExist:
        return Response({
            'success': False,
            'message': '消息不存在'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员-聊天室'],
    summary='获取禁言记录列表或创建禁言',
    description='GET: 获取所有禁言记录；POST: 创建新的禁言记录',
    parameters=[
        OpenApiParameter('user', OpenApiTypes.STR, description='用户名（可选）'),
        OpenApiParameter('room_id', OpenApiTypes.INT, description='聊天室ID（可选）'),
        OpenApiParameter('is_active', OpenApiTypes.BOOL, description='是否生效（可选）'),
    ]
)
def admin_chat_mutes(request):
    """
    获取禁言记录列表或创建禁言
    GET /api/admin/chat/mutes/ - 获取列表
    POST /api/admin/chat/mutes/ - 创建禁言
    """
    if request.method == 'POST':
        # 创建禁言
        serializer = AdminChatMuteCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']
        room = serializer.validated_data.get('room')
        reason = serializer.validated_data.get('reason', '')
        mute_type = serializer.validated_data.get('mute_type', 'room')
        expires_at = serializer.validated_data.get('expires_at')
        
        # 如果是全局禁言，room应该为None
        if mute_type == 'global':
            room = None
        
        # 创建禁言记录
        mute = ChatMute.objects.create(
            user=user,
            room=room,
            muted_by=request.user,
            reason=reason,
            mute_type=mute_type,
            expires_at=expires_at,
            is_active=True,
        )
        
        # 通过WebSocket通知用户被禁言
        if room:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f'chat_{room.id}',
                {
                    'type': 'user_muted',
                    'user_id': user.username,
                    'reason': reason,
                    'expires_at': expires_at.isoformat() if expires_at else None,
                },
            )
        
        serializer_response = AdminChatMuteSerializer(mute)
        return Response({
            'success': True,
            'message': '禁言成功',
            'data': serializer_response.data
        }, status=status.HTTP_201_CREATED)
    else:
        # 获取列表
        queryset = ChatMute.objects.select_related('user', 'room', 'muted_by').order_by('-created_at')
        
        # 用户名过滤
        username = request.query_params.get('user')
        if username:
            queryset = queryset.filter(user__username=username)
        
        # 聊天室过滤
        room_id = request.query_params.get('room_id')
        if room_id:
            queryset = queryset.filter(room_id=room_id)
        
        # 是否生效过滤
        is_active = request.query_params.get('is_active')
        if is_active is not None:
            is_active = is_active.lower() == 'true'
            queryset = queryset.filter(is_active=is_active)
        
        serializer = AdminChatMuteSerializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员-聊天室'],
    summary='禁言用户',
    description='对用户进行禁言操作',
)
def admin_mute_user(request):
    """
    禁言用户
    POST /api/admin/chat/mute/ 或 POST /api/admin/chat/mutes/
    """
    serializer = AdminChatMuteCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    user = serializer.validated_data['user']
    room = serializer.validated_data.get('room')
    reason = serializer.validated_data.get('reason', '')
    mute_type = serializer.validated_data.get('mute_type', 'room')
    expires_at = serializer.validated_data.get('expires_at')
    
    # 如果是全局禁言，room应该为None
    if mute_type == 'global':
        room = None
    
    # 创建禁言记录
    mute = ChatMute.objects.create(
        user=user,
        room=room,
        muted_by=request.user,
        reason=reason,
        mute_type=mute_type,
        expires_at=expires_at,
        is_active=True,
    )
    
    # 通过WebSocket通知用户被禁言
    if room:
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f'chat_{room.id}',
            {
                'type': 'user_muted',
                'user_id': user.username,
                'reason': reason,
                'expires_at': expires_at.isoformat() if expires_at else None,
            },
        )
    
    serializer_response = AdminChatMuteSerializer(mute)
    return Response({
        'success': True,
        'message': '禁言成功',
        'data': serializer_response.data
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员-聊天室'],
    summary='解除禁言',
    description='解除用户的禁言状态',
)
def admin_unmute_user(request, mute_id):
    """
    解除禁言
    POST /api/admin/chat/unmute/{mute_id}/
    """
    try:
        mute = ChatMute.objects.get(id=mute_id)
        mute.is_active = False
        mute.save()
        
        # 通过WebSocket通知用户解除禁言
        if mute.room:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f'chat_{mute.room.id}',
                {
                    'type': 'user_unmuted',
                    'user_id': mute.user.username,
                },
            )
        
        return Response({
            'success': True,
            'message': '已解除禁言'
        })
    except ChatMute.DoesNotExist:
        return Response({
            'success': False,
            'message': '禁言记录不存在'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员-聊天室'],
    summary='获取聊天统计信息',
    description='获取聊天室相关的统计数据',
)
def admin_chat_stats(request):
    """
    获取聊天统计信息
    GET /api/admin/chat/stats/
    """
    from datetime import timedelta
    
    # 今日消息数
    today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_messages = ChatMessage.objects.filter(created_at__gte=today_start).count()
    
    # 在线用户数（这里简化处理，实际应该从WebSocket连接中获取）
    # 暂时返回活跃用户数作为近似值
    online_users = User.objects.filter(is_active=True).count()
    
    # 被禁言用户数
    muted_users = ChatMute.objects.filter(is_active=True).count()
    
    # 聊天室总数
    total_rooms = ChatRoom.objects.count()
    
    return Response({
        'success': True,
        'data': {
            'totalRooms': total_rooms,
            'todayMessages': today_messages,
            'mutedUsers': muted_users,
            'onlineUsers': online_users,
        }
    })


@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员-聊天室'],
    summary='切换聊天室状态',
    description='开启或关闭聊天室',
)
def admin_toggle_room_status(request, room_id):
    """
    切换聊天室状态
    PATCH /api/admin/chat/rooms/{room_id}/toggle/
    """
    try:
        room = ChatRoom.objects.get(id=room_id)
        room.is_active = not room.is_active
        room.save()
        
        return Response({
            'success': True,
            'message': f'聊天室已{"开启" if room.is_active else "关闭"}',
            'data': AdminChatRoomSerializer(room).data
        })
    except ChatRoom.DoesNotExist:
        return Response({
            'success': False,
            'message': '聊天室不存在'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员-聊天室'],
    summary='获取聊天室消息',
    description='获取指定聊天室的消息列表',
    parameters=[
        OpenApiParameter('limit', OpenApiTypes.INT, description='返回消息数量限制', default=100),
    ]
)
def admin_room_messages(request, room_id):
    """
    获取聊天室消息
    GET /api/admin/chat/rooms/{room_id}/messages/
    """
    try:
        room = ChatRoom.objects.get(id=room_id)
    except ChatRoom.DoesNotExist:
        return Response({
            'success': False,
            'message': '聊天室不存在'
        }, status=status.HTTP_404_NOT_FOUND)
    
    queryset = room.messages.select_related('user', 'room').order_by('-created_at')
    
    limit = request.query_params.get('limit', 100)
    try:
        limit = max(1, min(int(limit), 500))
    except ValueError:
        limit = 100
    
    queryset = queryset[:limit]
    serializer = AdminChatMessageSerializer(queryset, many=True)
    return Response({
        'success': True,
        'data': serializer.data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员-聊天室'],
    summary='搜索用户',
    description='根据用户名搜索用户',
    parameters=[
        OpenApiParameter('username', OpenApiTypes.STR, description='用户名', required=True),
    ]
)
def admin_search_user(request):
    """
    搜索用户
    GET /api/admin/chat/users/search/?username=xxx
    """
    username = request.query_params.get('username')
    if not username:
        return Response({
            'success': False,
            'message': '缺少username参数'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        user = User.objects.get(username=username)
        return Response({
            'success': True,
            'data': {
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                }
            }
        })
    except User.DoesNotExist:
        return Response({
            'success': True,
            'data': {
                'user': None
            }
        })


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员-聊天室'],
    summary='违禁词列表/新增',
    description='获取或新增聊天室违禁词',
    parameters=[
        OpenApiParameter('keyword', OpenApiTypes.STR, description='按词汇模糊搜索'),
        OpenApiParameter('is_active', OpenApiTypes.BOOL, description='按启用状态筛选'),
    ]
)
def admin_chat_forbidden_words(request):
    """
    GET /api/admin/chat/forbidden-words/
    POST /api/admin/chat/forbidden-words/
    """
    queryset = ChatForbiddenWord.objects.all().order_by('-created_at')

    keyword = request.query_params.get('keyword')
    if keyword:
        queryset = queryset.filter(word__icontains=keyword)

    is_active = request.query_params.get('is_active')
    if is_active is not None:
        queryset = queryset.filter(is_active=is_active.lower() == 'true')

    if request.method == 'GET':
        serializer = AdminChatForbiddenWordSerializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })

    serializer = AdminChatForbiddenWordSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(created_by=request.user)
    invalidate_forbidden_words_cache()

    return Response({
        'success': True,
        'message': '违禁词已创建',
        'data': serializer.data
    }, status=status.HTTP_201_CREATED)


@api_view(['PATCH', 'DELETE', 'GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
@extend_schema(
    tags=['管理员-聊天室'],
    summary='违禁词详情/修改/删除',
    description='查询、更新或删除指定违禁词'
)
def admin_chat_forbidden_word_detail(request, pk):
    """
    GET/PATCH/DELETE /api/admin/chat/forbidden-words/{id}/
    """
    try:
        forbidden_word = ChatForbiddenWord.objects.get(pk=pk)
    except ChatForbiddenWord.DoesNotExist:
        return Response({
            'success': False,
            'message': '违禁词不存在'
        }, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = AdminChatForbiddenWordSerializer(forbidden_word)
        return Response({
            'success': True,
            'data': serializer.data
        })

    if request.method == 'DELETE':
        forbidden_word.delete()
        invalidate_forbidden_words_cache()
        return Response({
            'success': True,
            'message': '违禁词已删除'
        })

    serializer = AdminChatForbiddenWordSerializer(
        forbidden_word, data=request.data, partial=True
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    invalidate_forbidden_words_cache()

    return Response({
        'success': True,
        'message': '违禁词已更新',
        'data': serializer.data
    })

