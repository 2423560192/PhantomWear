"""
支付系统视图
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from apps.scores.models import ScoreManager
from drf_spectacular.utils import extend_schema
from drf_spectacular.types import OpenApiTypes
from .models import PaymentOrder, RechargePackage
import time
import random
import string
from django.utils import timezone
import requests
import logging

from .hupi import HupiClient

logger = logging.getLogger(__name__)


@extend_schema(
    tags=['支付系统'],
    summary='获取充值套餐列表',
    description='获取所有可用的充值套餐列表，包括价格和积分信息',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': [
                        {
                            'id': 'package1',
                            'name': '基础套餐',
                            'price': 10.0,
                            'score': 100
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([AllowAny])  # 允许未登录用户查看套餐
def packages(request):
    """
    获取充值套餐列表
    GET /api/payments/packages/
    """
    # 优先从数据库读取，如果没有则从settings读取（兼容旧数据）
    db_packages = RechargePackage.objects.filter(is_active=True).order_by('sort_order', 'price')
    
    if db_packages.exists():
        packages = []
        for pkg in db_packages:
            packages.append({
                'id': pkg.package_id,
                'name': pkg.name,
                'price': float(pkg.price),
                'score': pkg.score,
            })
    else:
        # 兼容旧配置
        packages = []
        for pid, cfg in settings.RECHARGE_PACKAGES.items():
            packages.append({
                'id': pid,
                'name': cfg['name'],
                'price': float(cfg['price']),
                'score': cfg['score'],
            })
    
    return Response({
        'success': True,
        'data': packages
    })


@extend_schema(
    tags=['支付系统'],
    summary='创建支付订单',
    description='创建充值订单，返回支付链接，支持微信和支付宝支付',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'package_id': {
                    'type': 'string',
                    'description': '套餐ID'
                },
                'payment_method': {
                    'type': 'string',
                    'description': '支付方式：wechat（微信）或 alipay（支付宝）',
                    'enum': ['wechat', 'alipay'],
                    'default': 'wechat'
                }
            },
            'required': ['package_id']
        }
    },
    responses={
        200: {
            'description': '创建成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'order_id': 'u_testuser_package1_1234567890_abc12345',
                        'payment_url': 'https://xunhupay.com/pay?order_id=...',
                        'amount': 10.0,
                        'score': 100
                    }
                }
            }
        },
        400: {'description': '创建失败，无效的套餐ID'}
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_payment(request):
    """
    创建支付订单
    POST /api/payments/create/
    """
    package_id = request.data.get('package_id')
    payment_method = request.data.get('payment_method', 'wechat')
    
    # 优先从数据库读取，如果没有则从settings读取（兼容旧数据）
    try:
        package_obj = RechargePackage.objects.get(package_id=package_id, is_active=True)
        package = {
            'name': package_obj.name,
            'price': float(package_obj.price),
            'score': package_obj.score,
        }
    except RechargePackage.DoesNotExist:
        # 兼容旧配置
        if package_id not in settings.RECHARGE_PACKAGES:
            return Response({
                'success': False,
                'message': '无效的套餐ID'
            }, status=status.HTTP_400_BAD_REQUEST)
        package = settings.RECHARGE_PACKAGES[package_id]
    
    # 生成订单号
    timestamp = int(time.time())
    random_str = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
    order_id = f"u_{request.user.username}_{package_id}_{timestamp}_{random_str}"
    
    # 创建订单
    order = PaymentOrder.objects.create(
        order_id=order_id,
        user=request.user,
        package_id=package_id,
        amount=package['price'],
        score=package['score'],
        payment_method=payment_method
    )
    
    # 使用时间戳作为 nonce_str，与 hupijiao_v3_python.py 示例保持一致
    current_time = int(time.time())
    hupi_payload = {
        "version": "1.1",
        "lang": "zh-cn",
        "plugins": "django",
        "appid": settings.HUPIJIAO_CONFIG.get('appid'),
        "trade_order_id": order_id,
        "payment": payment_method,
        "is_app": "Y",
        "total_fee": str(package['price']),
        "title": package['name'],
        "description": f"积分充值 {package['score']}",
        "time": str(current_time),
        "notify_url": settings.HUPIJIAO_CONFIG.get('notify_url'),
        "return_url": settings.HUPIJIAO_CONFIG.get('return_url'),
        "callback_url": settings.HUPIJIAO_CONFIG.get('callback_url'),
        "nonce_str": str(current_time),  # 使用时间戳，与示例保持一致
        "attach": order_id,
    }

    payment_url = ''
    extra = {
        'provider': 'hupijiao',
        'request': hupi_payload,
    }

    try:
        client = HupiClient()
        logger.info(f'创建支付订单: {order_id}, 金额: {package["price"]}, 支付方式: {payment_method}')
        signed_payload, resp_json = client.create_payment(hupi_payload)
        extra['request'] = signed_payload
        extra['response'] = resp_json
        
        # 虎皮椒返回的格式可能是 {'code': 200, 'url': '...'} 或 {'errcode': 0, 'url': '...'}
        if resp_json.get('code') in (200, '200') or resp_json.get('errcode') == 0:
            payment_url = resp_json.get('url') or resp_json.get('pay_url') or ''
            if payment_url:
                logger.info(f'支付链接生成成功: {order_id}, URL: {payment_url}')
            else:
                logger.warning(f'支付链接为空: {order_id}, 响应: {resp_json}')
        else:
            error_msg = resp_json.get('errmsg') or resp_json.get('message') or '未知错误'
            logger.error(f'创建支付订单失败: {order_id}, 错误: {error_msg}, 响应: {resp_json}')
            extra['error'] = error_msg
            
    except requests.RequestException as exc:
        error_msg = f'网络请求异常: {str(exc)}'
        logger.exception(f'创建支付订单网络异常: {order_id}, 错误: {error_msg}')
        extra['error'] = error_msg
    except Exception as exc:
        error_msg = f'系统异常: {str(exc)}'
        logger.exception(f'创建支付订单异常: {order_id}, 错误: {error_msg}')
        extra['error'] = error_msg

    if not payment_url:
        logger.warning(f'支付链接为空，使用默认链接: {order_id}')
        payment_url = f"https://xunhupay.com/pay?order_id={order_id}"

    order.extra = extra
    order.save(update_fields=['extra'])

    return Response(
        {
            'success': True,
            'data': {
                'order_id': order_id,
                'payment_url': payment_url,
                'amount': float(package['price']),
                'score': package['score'],
            },
        }
    )


@extend_schema(
    tags=['支付系统'],
    summary='支付回调接口',
    description='支付平台回调接口（虎皮椒），用于接收支付结果通知，自动充值积分',
    request={
        'application/x-www-form-urlencoded': {
            'type': 'object',
            'description': '支付平台回调参数'
        }
    },
    responses={
        200: {
            'description': '处理成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '支付成功'
                }
            }
        },
        400: {'description': '处理失败，签名验证失败或订单不存在'}
    },
    exclude=True  # 不在文档中显示，这是回调接口
)
@api_view(['POST'])
@permission_classes([AllowAny])  # 支付回调不需要认证
@csrf_exempt  # 豁免 CSRF 验证，因为这是外部回调（放在最外层）
def payment_notify(request):
    """
    支付回调接口
    POST /api/payments/notify/
    虎皮椒支付成功后会异步回调此接口
    """
    try:
        # 虎皮椒回调可能使用 form-data 或 JSON 格式
        # 优先使用 request.POST（form-data），如果没有则使用 request.data（JSON）
        if request.POST:
            payload = dict(request.POST.items())
            # 将 QueryDict 转换为普通字典，并处理列表值
            for key, value in payload.items():
                if isinstance(value, list) and len(value) == 1:
                    payload[key] = value[0]
        else:
            payload = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        
        logger.info(f'收到支付回调: {payload}')
        
        client = HupiClient()

        # 验证签名
        if not client.verify_notify(payload):
            logger.warning(f'签名验证失败: {payload}')
            return Response({'errcode': 1, 'errmsg': '签名验证失败'}, status=status.HTTP_400_BAD_REQUEST)

        # 获取订单号（虎皮椒可能使用 trade_order_id 或 order_id）
        order_id = payload.get('trade_order_id') or payload.get('order_id')
        if not order_id:
            logger.warning(f'缺少订单号: {payload}')
            return Response({'errcode': 1, 'errmsg': '缺少订单号'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            order = PaymentOrder.objects.get(order_id=order_id)
            
            # 如果订单已经处理过，直接返回成功（防止重复处理）
            if order.status == 'paid':
                logger.info(f'订单已处理: {order_id}')
                return Response({'errcode': 0, 'errmsg': '订单已处理'})
            
            # 检查支付状态
            # 虎皮椒回调中，status 字段可能的值：OD（支付成功）、其他状态
            order_status = payload.get('status', '').upper()
            trade_status = payload.get('trade_status', '').upper()
            
            # 虎皮椒支付成功的状态标识
            success_statuses = {'OD', 'SUCCESS', 'COMPLETED', 'PAID', 'TRADE_SUCCESS'}
            
            # 判断是否支付成功
            is_success = (
                order_status in success_statuses or 
                trade_status in success_statuses or
                payload.get('open_order_id')  # 如果有 open_order_id，通常表示支付成功
            )
            
            if not is_success:
                logger.warning(f'订单未完成: {order_id}, status={order_status}, trade_status={trade_status}')
                # 即使未完成，也记录回调信息
                order.extra = {**order.extra, 'notify': payload, 'last_notify_time': timezone.now().isoformat()}
                order.save(update_fields=['extra'])
                return Response({'errcode': 1, 'errmsg': '订单未完成'}, status=status.HTTP_400_BAD_REQUEST)

            # 更新订单状态
            order.status = 'paid'
            order.paid_at = timezone.now()
            order.extra = {**order.extra, 'notify': payload, 'notify_time': timezone.now().isoformat()}
            order.save(update_fields=['status', 'paid_at', 'extra'])
            
            logger.info(f'订单支付成功: {order_id}, 用户: {order.user.username}, 积分: {order.score}')
            
            # 充值积分
            success, after_score = ScoreManager.add_score(
                username=order.user.username,
                amount=order.score,
                feature='RECHARGE',
                extra={
                    'order_id': order_id, 
                    'amount': float(order.amount),
                    'package_id': order.package_id
                }
            )
            
            if success:
                logger.info(f'积分充值成功: {order.user.username}, 充值前: {after_score - order.score}, 充值后: {after_score}')
                # 虎皮椒要求返回特定格式
                return Response({'errcode': 0, 'errmsg': 'success'})
            else:
                logger.error(f'积分充值失败: {order_id}, 用户: {order.user.username}')
                return Response({'errcode': 1, 'errmsg': '积分充值失败'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                
        except PaymentOrder.DoesNotExist:
            logger.error(f'订单不存在: {order_id}')
            return Response({'errcode': 1, 'errmsg': '订单不存在'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.exception(f'处理支付回调异常: {order_id}, 错误: {str(e)}')
            return Response({'errcode': 1, 'errmsg': f'处理失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        logger.exception(f'支付回调处理异常: {str(e)}')
        return Response({'errcode': 1, 'errmsg': f'系统错误: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    tags=['支付系统'],
    summary='查询订单状态',
    description='查询指定订单的支付状态和详情',
    responses={
        200: {
            'description': '查询成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'order_id': 'u_testuser_package1_1234567890_abc12345',
                        'status': 'paid',
                        'amount': 10.0,
                        'score': 100
                    }
                }
            }
        },
        404: {'description': '订单不存在'}
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def payment_status(request, order_id):
    """
    查询订单状态
    GET /api/payments/status/{order_id}/
    """
    try:
        order = PaymentOrder.objects.get(order_id=order_id, user=request.user)
        return Response({
            'success': True,
            'data': {
                'order_id': order.order_id,
                'status': order.status,
                'amount': float(order.amount),
                'score': order.score
            }
        })
    except PaymentOrder.DoesNotExist:
        return Response({
            'success': False,
            'message': '订单不存在'
        }, status=status.HTTP_404_NOT_FOUND)

