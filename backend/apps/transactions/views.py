"""
交易相关视图
"""
import random
import string
import time

from django.db import transaction
from django.db.models import F, Sum, Count
from django.db.models.functions import ExtractYear, ExtractMonth
from rest_framework import permissions, status, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from apps.scores.models import ScoreManager
from apps.works.models import Work
from apps.works.serializers import WorkSerializer
from .models import WorkPurchase
from .serializers import PurchaseRequestSerializer, WorkPurchaseSerializer


def generate_order_no(prefix='T'):
    ts = int(time.time())
    rand = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"{prefix}{ts}{rand}"


@extend_schema(
    tags=['交易系统'],
    summary='购买作品',
    description='购买指定作品，扣除积分并给创作者分成',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'work_id': {
                    'type': 'integer',
                    'description': '作品ID'
                }
            },
            'required': ['work_id']
        }
    },
    responses={
        200: {
            'description': '购买成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '购买成功',
                    'data': {
                        'order_no': 'T1234567890ABC123',
                        'download_url': 'https://example.com/file.png',
                        'balance': 950
                    }
                }
            }
        },
        400: {'description': '购买失败，积分不足或已购买'}
    }
)
class PurchaseWorkView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = PurchaseRequestSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        work = serializer.context['work']

        existing = WorkPurchase.objects.filter(work=work, buyer=request.user).first()
        if existing:
            return Response(
                {
                    'success': True,
                    'message': '已购买该作品',
                    'data': {
                        'order_no': existing.order_no,
                        'download_url': work.file_url,
                        'balance': request.user.count,
                    },
                }
            )

        price = work.price
        creator_share, platform_share = WorkPurchase.split_amount(price)

        with transaction.atomic():
            if price > 0:
                ok, balance, message = ScoreManager.deduct_score(
                    username=request.user.username,
                    amount=price,
                    feature='PURCHASE',
                    extra={'work_id': work.id, 'work_title': work.title},
                )
                if not ok:
                    return Response(
                        {'success': False, 'message': message or '积分不足'},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
            else:
                balance = request.user.count

            order_no = generate_order_no()
            purchase = WorkPurchase.objects.create(
                order_no=order_no,
                work=work,
                buyer=request.user,
                creator=work.user,
                price=price,
                creator_share=creator_share,
                platform_share=platform_share,
                extra={'balance_after': balance},
            )

            # 创作者分成
            if creator_share > 0:
                ScoreManager.add_score(
                    username=work.user.username,
                    amount=creator_share,
                    feature='EARNINGS',
                    extra={'order_no': order_no, 'work_id': work.id},
                )

            Work.objects.filter(pk=work.pk).update(
                purchase_count=F('purchase_count') + 1,
            )

        return Response(
            {
                'success': True,
                'message': '购买成功',
                'data': {
                    'order_no': purchase.order_no,
                    'download_url': work.file_url,
                    'balance': balance,
                },
            }
        )


@extend_schema(
    tags=['交易系统'],
    summary='购买历史',
    description='获取当前用户的购买历史记录',
    responses={
        200: {'description': '获取成功'}
    }
)
class PurchaseHistoryView(generics.ListAPIView):
    serializer_class = WorkPurchaseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return WorkPurchase.objects.select_related('work', 'buyer', 'creator').filter(
            buyer=self.request.user
        )

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset().order_by('-created_at')
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


@extend_schema(
    tags=['交易系统'],
    summary='查询购买状态',
    description='查询指定作品的购买状态',
    responses={
        200: {
            'description': '查询成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'purchased': True,
                        'work': {}
                    }
                }
            }
        }
    }
)
class PurchaseStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, work_id):
        purchased = WorkPurchase.objects.filter(work_id=work_id, buyer=request.user).exists()
        work = Work.objects.filter(pk=work_id).first()
        if work:
            work._is_purchased = purchased or work.is_free or work.user == request.user
            serializer = WorkSerializer(work, context={'request': request})
            work_data = serializer.data
        else:
            work_data = None
        return Response(
            {
                'success': True,
                'data': {
                    'purchased': purchased,
                    'work': work_data,
                },
            }
        )


@extend_schema(
    tags=['交易系统'],
    summary='创作者收益统计',
    description='获取创作者的收益统计信息，包括总收益、今日收益、月度收益、图表数据等',
    parameters=[
        OpenApiParameter('months', OpenApiTypes.INT, description='图表显示的月数（1-12），默认6'),
    ],
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'total_earnings': 1000,
                        'total_orders': 50,
                        'today_earnings': 100,
                        'today_orders': 5,
                        'month_earnings': 500,
                        'month_orders': 25,
                        'chart': [],
                        'top_works': [],
                        'recent_orders': []
                    }
                }
            }
        }
    }
)
class CreatorEarningsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        queryset = WorkPurchase.objects.filter(
            creator=request.user,
            status=WorkPurchase.STATUS_COMPLETED,
        ).select_related('work', 'buyer')

        aggregates = queryset.aggregate(
            total_earnings=Sum('creator_share'),
            total_orders=Count('id'),
        )
        total_earnings = aggregates.get('total_earnings') or 0
        total_orders = aggregates.get('total_orders') or 0

        today = timezone.now().date()
        today_data = queryset.filter(created_at__date=today).aggregate(
            earnings=Sum('creator_share'),
            orders=Count('id'),
        )
        today_earnings = today_data.get('earnings') or 0
        today_orders = today_data.get('orders') or 0

        first_day_month = today.replace(day=1)
        month_data = queryset.filter(created_at__date__gte=first_day_month).aggregate(
            earnings=Sum('creator_share'),
            orders=Count('id'),
        )
        month_earnings = month_data.get('earnings') or 0
        month_orders = month_data.get('orders') or 0

        month_count = int(request.query_params.get('months', 6))
        month_count = max(1, min(month_count, 12))

        def generate_month_keys(count):
            now = timezone.now()
            year = now.year
            month = now.month
            keys = []
            for _ in range(count):
                keys.append((year, month))
                month -= 1
                if month == 0:
                    month = 12
                    year -= 1
            keys.reverse()
            return keys

        # 使用 ExtractYear 和 ExtractMonth 避免时区问题，在 Python 层面进行分组
        monthly_queryset = (
            queryset.filter(created_at__isnull=False)
            .annotate(
                year=ExtractYear('created_at'),
                month=ExtractMonth('created_at'),
            )
            .values('year', 'month')
            .annotate(earnings=Sum('creator_share'), orders=Count('id'))
        )
        monthly_map = {}
        for item in monthly_queryset:
            try:
                year = item.get('year')
                month = item.get('month')
                if year and month:
                    key = f"{year:04d}-{month:02d}"
                    monthly_map[key] = {
                        'month': key,
                        'earnings': item['earnings'] or 0,
                        'orders': item['orders'] or 0,
                    }
            except (ValueError, TypeError, AttributeError):
                # 跳过无效的日期值
                continue

        chart_data = []
        for year, month in generate_month_keys(month_count):
            key = f"{year:04d}-{month:02d}"
            chart_data.append(
                monthly_map.get(
                    key,
                    {
                        'month': key,
                        'earnings': 0,
                        'orders': 0,
                    },
                )
            )

        top_works_queryset = (
            queryset.values('work_id', 'work__title', 'work__cover_url')
            .annotate(
                earnings=Sum('creator_share'),
                orders=Count('id'),
            )
            .order_by('-earnings')[:5]
        )
        top_works = [
            {
                'work_id': item['work_id'],
                'title': item['work__title'],
                'cover_url': item['work__cover_url'],
                'earnings': item['earnings'] or 0,
                'orders': item['orders'] or 0,
            }
            for item in top_works_queryset
        ]

        recent_orders = []
        for purchase in queryset.order_by('-created_at')[:10]:
            recent_orders.append(
                {
                    'order_no': purchase.order_no,
                    'work_id': purchase.work_id,
                    'work_title': purchase.work.title if purchase.work else '',
                    'buyer': purchase.buyer.username if purchase.buyer else '',
                    'price': purchase.price,
                    'creator_share': purchase.creator_share,
                    'created_at': purchase.created_at.isoformat() if purchase.created_at else '',
                }
            )

        return Response(
            {
                'success': True,
                'data': {
                    'total_earnings': total_earnings,
                    'total_orders': total_orders,
                    'today_earnings': today_earnings,
                    'today_orders': today_orders,
                    'month_earnings': month_earnings,
                    'month_orders': month_orders,
                    'chart': chart_data,
                    'top_works': top_works,
                    'recent_orders': recent_orders,
                },
            }
        )

