"""
用户认证模块测试
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone
from datetime import timedelta
from .models import User, OTPCode


class UserAuthTestCase(TestCase):
    """用户认证测试用例"""
    
    def setUp(self):
        """测试前准备"""
        self.client = APIClient()
        self.register_url = reverse('register')
        self.login_url = reverse('login')
        self.logout_url = reverse('logout')
        self.user_info_url = reverse('user-info')
        self.send_otp_url = reverse('send-otp')
        self.change_password_url = reverse('change-password')
        self.reset_password_url = reverse('reset-password')
        self.refresh_token_url = reverse('refresh-token')
        
        # 创建测试用户
        self.test_user = User.objects.create_user(
            username='testuser',
            password='password123',
            phone='13800138000',
            email='test@example.com'
        )
    
    def test_user_register_success(self):
        """测试用户注册成功"""
        data = {
            'username': 'newuser',
            'password': 'password123',
            'password_confirm': 'password123',
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['success'])
        self.assertIn('tokens', response.data['data'])
        self.assertTrue(User.objects.filter(username='newuser').exists())
    
    def test_user_register_duplicate_username(self):
        """测试用户名重复注册"""
        data = {
            'username': 'testuser',
            'password': 'password123',
            'password_confirm': 'password123',
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
    
    def test_user_register_password_mismatch(self):
        """测试密码不一致"""
        data = {
            'username': 'newuser',
            'password': 'password123',
            'password_confirm': 'password456',
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
    
    def test_user_register_with_phone_otp(self):
        """测试手机号注册（需要OTP）"""
        # 先创建OTP
        otp = OTPCode.objects.create(
            target='13900139000',
            code='123456',
            expires_at=timezone.now() + timedelta(minutes=10)
        )
        
        data = {
            'username': 'phoneuser',
            'phone': '13900139000',
            'password': 'password123',
            'password_confirm': 'password123',
            'otp_code': '123456',
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(phone='13900139000').exists())
        otp.refresh_from_db()
        self.assertTrue(otp.used)
    
    def test_user_login_username(self):
        """测试用户名登录"""
        data = {
            'username': 'testuser',
            'password': 'password123',
        }
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('tokens', response.data['data'])
        self.assertIn('zfyai_token', response.cookies)
    
    def test_user_login_phone(self):
        """测试手机号登录"""
        data = {
            'username': '13800138000',
            'password': 'password123',
        }
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
    
    def test_user_login_email(self):
        """测试邮箱登录"""
        data = {
            'username': 'test@example.com',
            'password': 'password123',
        }
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
    
    def test_user_login_wrong_password(self):
        """测试密码错误"""
        data = {
            'username': 'testuser',
            'password': 'wrongpassword',
        }
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
    
    def test_user_login_not_exists(self):
        """测试用户不存在"""
        data = {
            'username': 'nonexist',
            'password': 'password123',
        }
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
    
    def test_user_logout(self):
        """测试用户登出"""
        # 先登录
        refresh = RefreshToken.for_user(self.test_user)
        self.client.force_authenticate(user=self.test_user)
        
        response = self.client.post(self.logout_url, {
            'refresh': str(refresh)
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
    
    def test_get_user_info_authenticated(self):
        """测试已登录用户获取信息"""
        self.client.force_authenticate(user=self.test_user)
        response = self.client.get(self.user_info_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['data']['username'], 'testuser')
    
    def test_get_user_info_unauthenticated(self):
        """测试未登录用户获取信息"""
        response = self.client.get(self.user_info_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_send_otp_phone(self):
        """测试发送手机号验证码"""
        data = {'target': '13900139000'}
        response = self.client.post(self.send_otp_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertTrue(OTPCode.objects.filter(target='13900139000').exists())
    
    def test_send_otp_email(self):
        """测试发送邮箱验证码"""
        data = {'target': 'test@example.com'}
        response = self.client.post(self.send_otp_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
    
    def test_send_otp_invalid_phone(self):
        """测试无效手机号"""
        data = {'target': '12345'}
        response = self.client.post(self.send_otp_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_change_password_success(self):
        """测试修改密码成功"""
        self.client.force_authenticate(user=self.test_user)
        data = {
            'old_password': 'password123',
            'new_password': 'newpassword123',
            'new_password_confirm': 'newpassword123',
        }
        response = self.client.post(self.change_password_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        # 验证新密码
        self.test_user.refresh_from_db()
        self.assertTrue(self.test_user.check_password('newpassword123'))
    
    def test_change_password_wrong_old(self):
        """测试原密码错误"""
        self.client.force_authenticate(user=self.test_user)
        data = {
            'old_password': 'wrongpassword',
            'new_password': 'newpassword123',
            'new_password_confirm': 'newpassword123',
        }
        response = self.client.post(self.change_password_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
    
    def test_reset_password_success(self):
        """测试重置密码成功"""
        # 创建OTP
        otp = OTPCode.objects.create(
            target='test@example.com',
            code='123456',
            expires_at=timezone.now() + timedelta(minutes=10)
        )
        
        data = {
            'target': 'test@example.com',
            'otp_code': '123456',
            'new_password': 'newpassword123',
            'new_password_confirm': 'newpassword123',
        }
        response = self.client.post(self.reset_password_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        # 验证新密码
        self.test_user.refresh_from_db()
        self.assertTrue(self.test_user.check_password('newpassword123'))
        otp.refresh_from_db()
        self.assertTrue(otp.used)
    
    def test_refresh_token_success(self):
        """测试刷新Token成功"""
        refresh = RefreshToken.for_user(self.test_user)
        self.client.force_authenticate(user=self.test_user)
        data = {'refresh': str(refresh)}
        response = self.client.post(self.refresh_token_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('access', response.data['data'])


