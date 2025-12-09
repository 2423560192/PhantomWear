"""
积分系统视图
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q, Sum, Count
from django.utils import timezone
from datetime import datetime, timedelta
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
from .models import ScoreAudit, ScoreManager
from .serializers import ScoreAuditSerializer, ScoreHistoryQuerySerializer


@extend_schema(
    tags=['积分系统'],
    summary='查询积分历史',
    description='查询积分变动历史记录，支持按用户、功能类型、时间范围筛选，管理员可查看所有用户记录',
    parameters=[
        OpenApiParameter('username', OpenApiTypes.STR, description='用户名（仅管理员可用）'),
        OpenApiParameter('feature', OpenApiTypes.STR, description='功能类型筛选'),
        OpenApiParameter('start_date', OpenApiTypes.DATE, description='开始日期（YYYY-MM-DD）'),
        OpenApiParameter('end_date', OpenApiTypes.DATE, description='结束日期（YYYY-MM-DD）'),
        OpenApiParameter('page', OpenApiTypes.INT, description='页码，默认1'),
        OpenApiParameter('page_size', OpenApiTypes.INT, description='每页数量，默认20'),
    ],
    responses={
        200: {
            'description': '查询成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'records': [],
                        'total': 100,
                        'page': 1,
                        'page_size': 20,
                        'total_pages': 5
                    }
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def history(request):
    """
    查询积分历史
    GET /api/scores/history/
    """
    serializer = ScoreHistoryQuerySerializer(data=request.query_params)
    if not serializer.is_valid():
        return Response({
            'success': False,
            'message': '参数错误',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    queryset = ScoreAudit.objects.all()
    
    # 权限检查：普通用户只能查看自己的记录
    if not request.user.is_staff:
        queryset = queryset.filter(username=request.user.username)
    elif data.get('username'):
        queryset = queryset.filter(username=data['username'])
    
    # 功能类型筛选
    if data.get('feature'):
        queryset = queryset.filter(feature=data['feature'])
    
    # 时间范围筛选
    if data.get('start_date'):
        queryset = queryset.filter(ts__gte=data['start_date'])
    if data.get('end_date'):
        end_date = data['end_date'] + timedelta(days=1)
        queryset = queryset.filter(ts__lt=end_date)
    
    # 分页
    page = data.get('page', 1)
    page_size = data.get('page_size', 20)
    total = queryset.count()
    start = (page - 1) * page_size
    end = start + page_size
    
    records = queryset[start:end]
    serializer = ScoreAuditSerializer(records, many=True)
    
    return Response({
        'success': True,
        'data': {
            'records': serializer.data,
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size,
        }
    })


@extend_schema(
    tags=['积分系统'],
    summary='查询积分摘要',
    description='获取当前用户的积分统计摘要，包括总积分、今日积分变动等',
    responses={
        200: {
            'description': '查询成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'current_score': 1000,
                        'total_added': 5000,
                        'total_deducted': 4000,
                        'today_added': 100,
                        'today_deducted': 50
                    }
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def summary(request):
    """
    查询积分摘要
    GET /api/scores/summary/
    """
    user = request.user
    
    # 总积分变动
    total_added = ScoreAudit.objects.filter(
        username=user.username,
        delta__gt=0
    ).aggregate(total=Sum('delta'))['total'] or 0
    
    total_deducted = abs(ScoreAudit.objects.filter(
        username=user.username,
        delta__lt=0
    ).aggregate(total=Sum('delta'))['total'] or 0)
    
    # 今日积分变动
    today = timezone.now().date()
    today_added = ScoreAudit.objects.filter(
        username=user.username,
        delta__gt=0,
        ts__date=today
    ).aggregate(total=Sum('delta'))['total'] or 0
    
    today_deducted = abs(ScoreAudit.objects.filter(
        username=user.username,
        delta__lt=0,
        ts__date=today
    ).aggregate(total=Sum('delta'))['total'] or 0)
    
    return Response({
        'success': True,
        'data': {
            'current_score': user.count,
            'total_added': total_added,
            'total_deducted': total_deducted,
            'today_added': today_added,
            'today_deducted': today_deducted,
        }
    })


@extend_schema(
    tags=['积分系统'],
    summary='查询积分详情',
    description='按功能类型统计积分变动情况，查看各功能消耗和获得的积分',
    responses={
        200: {
            'description': '查询成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': [
                        {
                            'feature': 'EXTRACT',
                            'total_delta': -500,
                            'count': 10
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def details(request):
    """
    查询积分详情（按功能类型统计）
    GET /api/scores/details/
    """
    user = request.user
    
    # 按功能类型统计
    stats = ScoreAudit.objects.filter(
        username=user.username
    ).values('feature').annotate(
        total_delta=Sum('delta'),
        count=Count('id')
    ).order_by('-total_delta')
    
    return Response({
        'success': True,
        'data': list(stats)
    })


@extend_schema(
    tags=['积分系统'],
    summary='扣除积分',
    description='扣除用户积分（内部接口），通常由系统自动调用',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'amount': {
                    'type': 'number',
                    'description': '扣除的积分数量'
                },
                'feature': {
                    'type': 'string',
                    'description': '功能类型'
                },
                'extra': {
                    'type': 'object',
                    'description': '额外信息'
                },
                'allow_zero': {
                    'type': 'boolean',
                    'description': '是否允许扣除到负数'
                }
            },
            'required': ['amount']
        }
    },
    responses={
        200: {
            'description': '扣除成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '积分扣除成功',
                    'data': {
                        'after_score': 950
                    }
                }
            }
        },
        400: {'description': '扣除失败，积分不足'}
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def deduct(request):
    """
    扣除积分（内部接口，需要管理员权限或特殊权限）
    POST /api/scores/deduct/
    """
    amount = request.data.get('amount', 0)
    feature = request.data.get('feature', 'COST')
    extra = request.data.get('extra', {})
    allow_zero = request.data.get('allow_zero', False)
    
    if amount <= 0:
        return Response({
            'success': False,
            'message': '扣除金额必须大于0'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    success, after_score, message = ScoreManager.deduct_score(
        username=request.user.username,
        amount=amount,
        feature=feature,
        extra=extra,
        allow_zero=allow_zero
    )
    
    if success:
        return Response({
            'success': True,
            'message': message,
            'data': {
                'after_score': after_score
            }
        })
    else:
        return Response({
            'success': False,
            'message': message
        }, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    tags=['积分系统'],
    summary='增加积分',
    description='增加用户积分（管理员接口），用于手动充值或奖励',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'username': {
                    'type': 'string',
                    'description': '用户名，默认为当前用户'
                },
                'amount': {
                    'type': 'number',
                    'description': '增加的积分数量'
                },
                'feature': {
                    'type': 'string',
                    'description': '功能类型，默认MANUAL_ADD'
                },
                'extra': {
                    'type': 'object',
                    'description': '额外信息'
                }
            },
            'required': ['amount']
        }
    },
    responses={
        200: {
            'description': '增加成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '积分增加成功',
                    'data': {
                        'after_score': 1050
                    }
                }
            }
        },
        403: {'description': '无权限，需要管理员权限'}
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add(request):
    """
    增加积分（内部接口，需要管理员权限）
    POST /api/scores/add/
    """
    if not request.user.is_staff:
        return Response({
            'success': False,
            'message': '无权限'
        }, status=status.HTTP_403_FORBIDDEN)
    
    username = request.data.get('username', request.user.username)
    amount = request.data.get('amount', 0)
    feature = request.data.get('feature', 'MANUAL_ADD')
    extra = request.data.get('extra', {})
    
    if amount <= 0:
        return Response({
            'success': False,
            'message': '增加金额必须大于0'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    success, after_score = ScoreManager.add_score(
        username=username,
        amount=amount,
        feature=feature,
        extra=extra
    )
    
    if success:
        return Response({
            'success': True,
            'message': '积分增加成功',
            'data': {
                'after_score': after_score
            }
        })
    else:
        return Response({
            'success': False,
            'message': '积分增加失败'
        }, status=status.HTTP_400_BAD_REQUEST)

