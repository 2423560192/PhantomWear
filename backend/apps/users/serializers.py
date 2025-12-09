"""
用户序列化器
"""
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, OTPCode
from django.utils import timezone
from datetime import timedelta
import random
import string

from .captcha_utils import verify_captcha


class UserSerializer(serializers.ModelSerializer):
    """用户序列化器"""

    class Meta:
        model = User
        fields = ['username', 'phone', 'email', 'count', 'created_at', 'last_login', 'is_staff', 'is_superuser']
        read_only_fields = ['count', 'created_at', 'last_login', 'is_staff', 'is_superuser']


class UserRegisterSerializer(serializers.Serializer):
    """用户注册序列化器"""
    username = serializers.CharField(max_length=50)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)  # 手机号选填
    email = serializers.EmailField(required=True)  # 邮箱必填
    password = serializers.CharField(write_only=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True, min_length=6)
    otp_code = serializers.CharField(required=True)  # 验证码必填（邮箱验证码）
    captcha_code = serializers.CharField(write_only=True, required=False, allow_blank=True)
    captcha_key = serializers.CharField(write_only=True, required=False, allow_blank=True)

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({'password': '两次密码输入不一致'})

        # 验证用户名唯一性
        if User.objects.filter(username=attrs['username']).exists():
            raise serializers.ValidationError({'username': '用户名已存在'})

        # 验证邮箱唯一性（邮箱必填）
        if User.objects.filter(email=attrs['email']).exists():
            raise serializers.ValidationError({'email': '邮箱已被注册'})

        # 处理手机号：空字符串转换为 None，避免违反唯一性约束
        phone = attrs.get('phone', '').strip() if attrs.get('phone') else ''
        if phone:
        # 如果提供了手机号，验证手机号唯一性
            if User.objects.filter(phone=phone).exists():
                raise serializers.ValidationError({'phone': '手机号已被注册'})
            attrs['phone'] = phone
        else:
            # 空字符串或未提供时，设置为 None（MySQL unique 约束允许多个 NULL）
            attrs['phone'] = None

        # 图形验证码（如果前端传了，就校验；方便灰度启用）
        captcha_code = attrs.get('captcha_code')
        captcha_key = attrs.get('captcha_key')
        if captcha_code or captcha_key:
            if not (captcha_code and captcha_key):
                raise serializers.ValidationError({'captcha_code': '验证码参数不完整'})
            if not verify_captcha(captcha_key, captcha_code):
                raise serializers.ValidationError({'captcha_code': '图形验证码错误或已过期'})

        # 验证验证码（邮箱验证码必填）
        if not attrs.get('otp_code'):
            raise serializers.ValidationError({'otp_code': '请输入验证码'})

        # 验证邮箱OTP
        otp = OTPCode.objects.filter(
            target=attrs['email'],
            code=attrs['otp_code'],
            used=False
        ).first()
        if not otp or otp.is_expired():
            raise serializers.ValidationError({'otp_code': '验证码无效或已过期'})
        otp.used = True
        otp.save()

        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        validated_data.pop('otp_code', None)
        validated_data.pop('captcha_code', None)  # 移除图形验证码字段
        validated_data.pop('captcha_key', None)  # 移除图形验证码key字段
        password = validated_data.pop('password')
        
        # 如果手机号是空字符串，转换为 None，避免违反唯一性约束
        if 'phone' in validated_data and not validated_data['phone']:
            validated_data['phone'] = None
        
        user = User.objects.create_user(password=password, **validated_data)
        return user


class UserLoginSerializer(serializers.Serializer):
    """用户登录序列化器"""
    username = serializers.CharField()  # 可以是用户名、手机号或邮箱
    password = serializers.CharField(write_only=True)
    captcha_code = serializers.CharField(write_only=True, required=False, allow_blank=True)
    captcha_key = serializers.CharField(write_only=True, required=False, allow_blank=True)

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        # 图形验证码（如果前端传了，就校验）
        captcha_code = attrs.get('captcha_code')
        captcha_key = attrs.get('captcha_key')
        if captcha_code or captcha_key:
            if not (captcha_code and captcha_key):
                raise serializers.ValidationError({'captcha_code': '验证码参数不完整'})
            if not verify_captcha(captcha_key, captcha_code):
                raise serializers.ValidationError({'captcha_code': '图形验证码错误或已过期'})

        # 尝试通过用户名、手机号或邮箱查找用户
        user = None
        if '@' in username:
            try:
                user = User.objects.get(email=username)
            except User.DoesNotExist:
                pass
        elif username.isdigit():
            try:
                user = User.objects.get(phone=username)
            except User.DoesNotExist:
                pass

        if not user:
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                raise serializers.ValidationError({'username': '用户不存在'})

        # 验证密码
        if not user.check_password(password):
            raise serializers.ValidationError({'password': '密码错误'})

        if not user.is_active:
            raise serializers.ValidationError({'username': '账户已被禁用'})

        attrs['user'] = user
        return attrs


class SendOTPSerializer(serializers.Serializer):
    """发送OTP验证码序列化器"""
    target = serializers.CharField()  # 手机号或邮箱

    def validate(self, attrs):
        target = attrs['target']
        # 简单验证：手机号是数字，邮箱包含@
        if '@' in target:
            # 邮箱
            if not target.count('@') == 1:
                raise serializers.ValidationError({'target': '邮箱格式不正确'})
        else:
            # 手机号
            if not target.isdigit() or len(target) != 11:
                raise serializers.ValidationError({'target': '手机号格式不正确'})

        return attrs

    def create(self, validated_data):
        target = validated_data['target']
        code = ''.join(random.choices(string.digits, k=6))
        expires_at = timezone.now() + timedelta(minutes=5)

        # 创建或更新OTP
        otp, created = OTPCode.objects.update_or_create(
            target=target,
            defaults={
                'code': code,
                'expires_at': expires_at,
                'used': False,
            }
        )
        print('邮箱验证码：', code)
        # 发送邮件或短信
        if '@' in target:
            # 邮箱验证码
            from apps.users.email_utils import send_otp_email
            send_otp_email(target, code)
        else:
            # 手机号验证码（暂时打印，后续可接入短信服务）
            print(f"OTP Code for {target}: {code}")

        return otp


class ChangePasswordSerializer(serializers.Serializer):
    """修改密码序列化器"""
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=6)
    new_password_confirm = serializers.CharField(write_only=True, min_length=6)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({'new_password': '两次密码输入不一致'})
        return attrs


class ResetPasswordSerializer(serializers.Serializer):
    """重置密码序列化器"""
    target = serializers.CharField()  # 手机号或邮箱
    otp_code = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=6)
    new_password_confirm = serializers.CharField(write_only=True, min_length=6)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({'new_password': '两次密码输入不一致'})

        # 验证OTP
        otp = OTPCode.objects.filter(
            target=attrs['target'],
            code=attrs['otp_code'],
            used=False
        ).first()
        if not otp or otp.is_expired():
            raise serializers.ValidationError({'otp_code': '验证码无效或已过期'})

        attrs['otp'] = otp
        return attrs


class EmailLoginSerializer(serializers.Serializer):
    """邮箱验证码登录序列化器"""
    email = serializers.EmailField()  # 邮箱
    otp_code = serializers.CharField()  # 验证码
    captcha_code = serializers.CharField(write_only=True, required=False, allow_blank=True)
    captcha_key = serializers.CharField(write_only=True, required=False, allow_blank=True)

    def validate(self, attrs):
        email = attrs.get('email')
        otp_code = attrs.get('otp_code')

        # 图形验证码（如果前端传了，就校验）
        captcha_code = attrs.get('captcha_code')
        captcha_key = attrs.get('captcha_key')
        if captcha_code or captcha_key:
            if not (captcha_code and captcha_key):
                raise serializers.ValidationError({'captcha_code': '验证码参数不完整'})
            if not verify_captcha(captcha_key, captcha_code):
                raise serializers.ValidationError({'captcha_code': '图形验证码错误或已过期'})

        # 验证邮箱格式
        if '@' not in email:
            raise serializers.ValidationError({'email': '邮箱格式不正确'})

        # 查找用户
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({'email': '该邮箱未注册'})

        if not user.is_active:
            raise serializers.ValidationError({'email': '账户已被禁用'})

        # 验证OTP
        otp = OTPCode.objects.filter(
            target=email,
            code=otp_code,
            used=False
        ).first()
        if not otp or otp.is_expired():
            raise serializers.ValidationError({'otp_code': '验证码无效或已过期'})

        # 标记OTP为已使用
        otp.used = True
        otp.save()

        attrs['user'] = user
        return attrs
