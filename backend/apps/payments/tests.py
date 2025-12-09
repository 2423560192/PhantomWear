"""
支付系统模块测试
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from unittest.mock import patch, MagicMock
from apps.users.models import User
from apps.scores.models import ScoreManager
from .models import PaymentOrder


class PaymentSystemTestCase(TestCase):
    """支付系统测试用例"""
    
    def setUp(self):
        """测试前准备"""
        self.client = APIClient()
        self.packages_url = reverse('payment-packages')
        self.create_payment_url = reverse('payment-create')
        self.payment_notify_url = reverse('payment-notify')
        
        # 创建测试用户
        self.test_user = User.objects.create_user(
            username='testuser',
            password='password123'
        )
    
    def test_get_packages(self):
        """测试获取充值套餐列表"""
        self.client.force_authenticate(user=self.test_user)
        response = self.client.get(self.packages_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIsInstance(response.data['data'], list)
        self.assertGreater(len(response.data['data']), 0)
    
    @patch('apps.payments.views.HupiClient')
    def test_create_payment_success(self, mock_hupi_client):
        """测试创建支付订单成功"""
        # Mock虎皮椒客户端
        mock_client = MagicMock()
        mock_hupi_client.return_value = mock_client
        mock_client.create_payment.return_value = (
            {'hash': 'test'},
            {'code': 200, 'url': 'https://test.com/pay'}
        )
        
        self.client.force_authenticate(user=self.test_user)
        data = {
            'package_id': 'p1',
            'payment_method': 'wechat',
        }
        response = self.client.post(self.create_payment_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('order_id', response.data['data'])
        self.assertIn('payment_url', response.data['data'])
        
        # 验证订单创建
        order_id = response.data['data']['order_id']
        self.assertTrue(PaymentOrder.objects.filter(order_id=order_id).exists())
    
    def test_create_payment_invalid_package(self):
        """测试无效套餐ID"""
        self.client.force_authenticate(user=self.test_user)
        data = {
            'package_id': 'invalid',
            'payment_method': 'wechat',
        }
        response = self.client.post(self.create_payment_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
    
    @patch('apps.payments.views.HupiClient')
    def test_payment_notify_success(self, mock_hupi_client):
        """测试支付回调成功"""
        # 创建订单
        order = PaymentOrder.objects.create(
            order_id='test_order_123',
            user=self.test_user,
            package_id='p1',
            amount=10.00,
            score=100,
            status='pending'
        )
        
        # Mock签名验证
        mock_client = MagicMock()
        mock_hupi_client.return_value = mock_client
        mock_client.verify_notify.return_value = True
        
        # 模拟支付回调数据
        notify_data = {
            'trade_order_id': 'test_order_123',
            'status': 'OD',
            'hash': 'test_hash',
        }
        
        response = self.client.post(self.payment_notify_url, notify_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        
        # 验证订单状态更新
        order.refresh_from_db()
        self.assertEqual(order.status, 'paid')
        self.assertIsNotNone(order.paid_at)
        
        # 验证积分充值
        self.test_user.refresh_from_db()
        self.assertEqual(self.test_user.count, 100)
    
    @patch('apps.payments.views.HupiClient')
    def test_payment_notify_signature_failed(self, mock_hupi_client):
        """测试支付回调签名验证失败"""
        mock_client = MagicMock()
        mock_hupi_client.return_value = mock_client
        mock_client.verify_notify.return_value = False
        
        notify_data = {
            'trade_order_id': 'test_order_123',
            'status': 'OD',
            'hash': 'invalid_hash',
        }
        
        response = self.client.post(self.payment_notify_url, notify_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
    
    @patch('apps.payments.views.HupiClient')
    def test_payment_notify_already_paid(self, mock_hupi_client):
        """测试订单已支付（幂等性）"""
        # 创建已支付订单
        order = PaymentOrder.objects.create(
            order_id='test_order_123',
            user=self.test_user,
            package_id='p1',
            amount=10.00,
            score=100,
            status='paid'
        )
        
        mock_client = MagicMock()
        mock_hupi_client.return_value = mock_client
        mock_client.verify_notify.return_value = True
        
        notify_data = {
            'trade_order_id': 'test_order_123',
            'status': 'OD',
            'hash': 'test_hash',
        }
        
        response = self.client.post(self.payment_notify_url, notify_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('已处理', response.data['message'])
    
    def test_payment_status_success(self):
        """测试查询订单状态成功"""
        order = PaymentOrder.objects.create(
            order_id='test_order_123',
            user=self.test_user,
            package_id='p1',
            amount=10.00,
            score=100,
            status='paid'
        )
        
        self.client.force_authenticate(user=self.test_user)
        response = self.client.get(reverse('payment-status', kwargs={'order_id': 'test_order_123'}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['data']['status'], 'paid')
    
    def test_payment_status_not_found(self):
        """测试订单不存在"""
        self.client.force_authenticate(user=self.test_user)
        response = self.client.get(reverse('payment-status', kwargs={'order_id': 'nonexist'}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_payment_status_other_user(self):
        """测试查询他人订单"""
        other_user = User.objects.create_user(username='other', password='password123')
        order = PaymentOrder.objects.create(
            order_id='test_order_123',
            user=other_user,
            package_id='p1',
            amount=10.00,
            score=100,
        )
        
        self.client.force_authenticate(user=self.test_user)
        response = self.client.get(reverse('payment-status', kwargs={'order_id': 'test_order_123'}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)



