"""
用户认证视图
"""
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
from .models import User
from .captcha_utils import generate_captcha
from .serializers import (
    UserSerializer, UserRegisterSerializer, UserLoginSerializer,
    SendOTPSerializer, ChangePasswordSerializer, ResetPasswordSerializer,
    EmailLoginSerializer
)


@extend_schema(
    tags=['用户认证'],
    summary='用户注册',
    description='新用户注册接口，支持用户名、邮箱注册，手机号可选',
    request=UserRegisterSerializer,
    responses={
        201: {
            'description': '注册成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '注册成功',
                    'data': {
                        'user': {
                            'username': 'testuser',
                            'phone': '13900139000',
                            'email': 'test@example.com',
                            'count': 0
                        },
                        'tokens': {
                            'access': 'eyJ0eXAiOiJKV1QiLCJhbGc...',
                            'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGc...'
                        }
                    }
                }
            }
        },
        400: {'description': '注册失败，参数错误'}
    }
)
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register(request):
    """
    用户注册
    POST /api/auth/register/
    """
    serializer = UserRegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        # 生成JWT Token
        refresh = RefreshToken.for_user(user)
        return Response({
            'success': True,
            'message': '注册成功',
            'data': {
                'user': UserSerializer(user).data,
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh),
                }
            }
        }, status=status.HTTP_201_CREATED)
    return Response({
        'success': False,
        'message': '注册失败',
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    tags=['用户认证'],
    summary='用户登录',
    description='用户登录接口，支持用户名、手机号、邮箱登录',
    request=UserLoginSerializer,
    responses={
        200: {
            'description': '登录成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '登录成功',
                    'data': {
                        'user': {
                            'username': 'testuser',
                            'phone': '13900139000',
                            'email': 'test@example.com',
                            'count': 100
                        },
                        'tokens': {
                            'access': 'eyJ0eXAiOiJKV1QiLCJhbGc...',
                            'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGc...'
                        }
                    }
                }
            }
        },
        400: {'description': '登录失败，用户名或密码错误'}
    }
)
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login(request):
    """
    用户登录
    POST /api/auth/login/
    """
    serializer = UserLoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        # 更新最后登录时间
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])
        
        # 生成JWT Token
        refresh = RefreshToken.for_user(user)
        
        response = Response({
            'success': True,
            'message': '登录成功',
            'data': {
                'user': UserSerializer(user).data,
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh),
                }
            }
        })
        
        # 设置Cookie
        response.set_cookie(
            'zfyai_token',
            str(refresh.access_token),
            max_age=1*24*60*60,  # 1天
            httponly=True,
            samesite='Lax'
        )
        response.set_cookie(
            'zfyai_user',
            user.username,
            max_age=1*24*60*60,  # 1天
            httponly=False,
            samesite='Lax'
        )
        
        return response
    
    return Response({
        'success': False,
        'message': '登录失败',
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    tags=['用户认证'],
    summary='用户登出',
    description='用户登出接口，需要提供refresh token',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'refresh': {
                    'type': 'string',
                    'description': '刷新令牌'
                }
            },
            'required': ['refresh']
        }
    },
    responses={
        200: {
            'description': '登出成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '登出成功'
                }
            }
        }
    },
)
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout(request):
    """
    用户登出
    POST /api/auth/logout/
    """
    try:
        refresh_token = request.data.get('refresh')
        if refresh_token:
            token = RefreshToken(refresh_token)
            token.blacklist()
    except Exception:
        pass
    
    response = Response({
        'success': True,
        'message': '登出成功'
    })
    response.delete_cookie('zfyai_token')
    response.delete_cookie('zfyai_user')
    return response


@extend_schema(
    tags=['用户认证'],
    summary='获取当前用户信息',
    description='获取当前登录用户的详细信息',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'username': 'testuser',
                        'phone': '13900139000',
                        'email': 'test@example.com',
                        'count': 100,
                        'created_at': '2024-01-01T00:00:00Z',
                        'last_login': '2024-01-01T12:00:00Z'
                    }
                }
            }
        },
        401: {'description': '未认证'}
    },
)
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_info(request):
    """
    获取当前用户信息
    GET /api/auth/user-info/
    """
    serializer = UserSerializer(request.user)
    return Response({
        'success': True,
        'data': serializer.data
    })


@extend_schema(
    tags=['用户认证'],
    summary='发送OTP验证码',
    description='向邮箱发送6位数字验证码，有效期5分钟（也可用于手机号，但主要用于邮箱）',
    request=SendOTPSerializer,
    responses={
        200: {
            'description': '发送成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '验证码已发送'
                }
            }
        },
        400: {'description': '发送失败，手机号或邮箱格式错误'}
    }
)
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def send_otp(request):
    """
    发送OTP验证码
    POST /api/auth/send-otp/
    """
    serializer = SendOTPSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({
            'success': True,
            'message': '验证码已发送'
        })
    return Response({
        'success': False,
        'message': '发送失败',
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    tags=['用户认证'],
    summary='修改密码',
    description='已登录用户修改密码，需要提供原密码',
    request=ChangePasswordSerializer,
    responses={
        200: {
            'description': '修改成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '密码修改成功'
                }
            }
        },
        400: {'description': '修改失败，原密码错误或新密码格式不正确'}
    },
)
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def change_password(request):
    """
    修改密码
    POST /api/auth/change-password/
    """
    serializer = ChangePasswordSerializer(data=request.data)
    if serializer.is_valid():
        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            return Response({
                'success': False,
                'message': '原密码错误'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        return Response({
            'success': True,
            'message': '密码修改成功'
        })
    return Response({
        'success': False,
        'message': '修改失败',
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    tags=['用户认证'],
    summary='重置密码',
    description='通过手机号或邮箱和验证码重置密码',
    request=ResetPasswordSerializer,
    responses={
        200: {
            'description': '重置成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '密码重置成功'
                }
            }
        },
        400: {'description': '重置失败，验证码错误或用户不存在'}
    }
)
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def reset_password(request):
    """
    重置密码
    POST /api/auth/reset-password/
    """
    serializer = ResetPasswordSerializer(data=request.data)
    if serializer.is_valid():
        target = serializer.validated_data['target']
        # 查找用户
        user = None
        if '@' in target:
            try:
                user = User.objects.get(email=target)
            except User.DoesNotExist:
                pass
        else:
            try:
                user = User.objects.get(phone=target)
            except User.DoesNotExist:
                pass
        
        if not user:
            return Response({
                'success': False,
                'message': '用户不存在'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 设置新密码
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        # 标记OTP为已使用
        serializer.validated_data['otp'].used = True
        serializer.validated_data['otp'].save()
        
        return Response({
            'success': True,
            'message': '密码重置成功'
        })
    return Response({
        'success': False,
        'message': '重置失败',
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    tags=['用户认证'],
    summary='刷新Token',
    description='使用refresh token刷新access token',
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'refresh': {
                    'type': 'string',
                    'description': '刷新令牌'
                }
            },
            'required': ['refresh']
        }
    },
    responses={
        200: {
            'description': '刷新成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'access': 'eyJ0eXAiOiJKV1QiLCJhbGc...',
                        'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGc...'
                    }
                }
            }
        },
        400: {'description': '刷新失败，token无效或已过期'}
    },
)
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def refresh_token(request):
    """
    刷新Token
    POST /api/auth/refresh-token/
    """
    refresh_token = request.data.get('refresh')
    if not refresh_token:
        return Response({
            'success': False,
            'message': '缺少refresh token'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        refresh = RefreshToken(refresh_token)
        access_token = refresh.access_token
        return Response({
            'success': True,
            'data': {
                'access': str(access_token),
                'refresh': str(refresh),
            }
        })
    except Exception as e:
        return Response({
            'success': False,
            'message': 'Token刷新失败'
        }, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    tags=['用户认证'],
    summary='邮箱验证码登录',
    description='通过邮箱和验证码登录',
    request=EmailLoginSerializer,
    responses={
        200: {
            'description': '登录成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'message': '登录成功',
                    'data': {
                        'user': {
                            'username': 'testuser',
                            'phone': '13900139000',
                            'email': 'test@example.com',
                            'count': 100
                        },
                        'tokens': {
                            'access': 'eyJ0eXAiOiJKV1QiLCJhbGc...',
                            'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGc...'
                        }
                    }
                }
            }
        },
        400: {'description': '登录失败，验证码错误或手机号未注册'}
    }
)
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def email_login(request):
    """
    邮箱验证码登录
    POST /api/auth/email-login/
    """
    serializer = EmailLoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        # 更新最后登录时间
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])
        
        # 生成JWT Token
        refresh = RefreshToken.for_user(user)
        
        response = Response({
            'success': True,
            'message': '登录成功',
            'data': {
                'user': UserSerializer(user).data,
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh),
                }
            }
        })
        
        # 设置Cookie
        response.set_cookie(
            'zfyai_token',
            str(refresh.access_token),
            max_age=1*24*60*60,  # 1天
            httponly=True,
            samesite='Lax'
        )
        response.set_cookie(
            'zfyai_user',
            user.username,
            max_age=1*24*60*60,  # 1天
            httponly=False,
            samesite='Lax'
        )
        
        return response
    
    return Response({
        'success': False,
        'message': '登录失败',
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    tags=['用户认证'],
    summary='获取图形验证码',
    description='获取注册/登录使用的图形验证码，返回base64图片与验证码key',
    responses={
        200: {
            'description': '获取成功',
            'examples': {
                'application/json': {
                    'success': True,
                    'data': {
                        'captcha_key': 'captcha:abcdef...',
                        'image_base64': 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...'
                    }
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def captcha_image(request):
    """
    获取图形验证码
    GET /api/auth/captcha/
    """
    import base64

    key, _code, image_bytes = generate_captcha()
    image_base64 = 'data:image/png;base64,' + base64.b64encode(image_bytes).decode('utf-8')
    return Response({
        'success': True,
        'data': {
            'captcha_key': key,
            'image_base64': image_base64,
        }
    })

