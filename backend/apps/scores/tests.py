"""
积分系统模块测试
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from django.db import models
from datetime import timedelta
from apps.users.models import User
from .models import ScoreAudit, ScoreManager


class ScoreSystemTestCase(TestCase):
    """积分系统测试用例"""
    
    def setUp(self):
        """测试前准备"""
        self.client = APIClient()
        self.history_url = reverse('score-history')
        self.summary_url = reverse('score-summary')
        self.details_url = reverse('score-details')
        self.deduct_url = reverse('score-deduct')
        self.add_url = reverse('score-add')
        
        # 创建测试用户
        self.test_user = User.objects.create_user(
            username='testuser',
            password='password123'
        )
        self.test_user.count = 1000
        self.test_user.save()
        
        # 创建管理员用户
        self.admin_user = User.objects.create_user(
            username='admin',
            password='admin123'
        )
        self.admin_user.is_staff = True
        self.admin_user.save()
    
    def test_get_score_summary(self):
        """测试获取积分摘要"""
        self.client.force_authenticate(user=self.test_user)
        response = self.client.get(self.summary_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['data']['current_score'], 1000)
    
    def test_get_score_history(self):
        """测试获取积分历史"""
        # 创建一些积分记录
        ScoreManager.add_score('testuser', 100, 'MANUAL_ADD')
        ScoreManager.deduct_score('testuser', 50, 'COST')
        
        self.client.force_authenticate(user=self.test_user)
        response = self.client.get(self.history_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertGreaterEqual(len(response.data['data']['records']), 2)
    
    def test_get_score_history_with_filter(self):
        """测试按功能类型筛选积分历史"""
        ScoreManager.add_score('testuser', 100, 'RECHARGE')
        ScoreManager.deduct_score('testuser', 50, 'EXTRACT')
        
        self.client.force_authenticate(user=self.test_user)
        response = self.client.get(self.history_url, {'feature': 'RECHARGE'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        records = response.data['data']['records']
        self.assertTrue(all(r['feature'] == 'RECHARGE' for r in records))
    
    def test_get_score_details(self):
        """测试获取积分详情"""
        ScoreManager.add_score('testuser', 100, 'RECHARGE')
        ScoreManager.deduct_score('testuser', 50, 'EXTRACT')
        
        self.client.force_authenticate(user=self.test_user)
        response = self.client.get(self.details_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIsInstance(response.data['data'], list)
    
    def test_deduct_score_success(self):
        """测试扣除积分成功"""
        self.client.force_authenticate(user=self.test_user)
        data = {
            'amount': 100,
            'feature': 'EXTRACT',
        }
        response = self.client.post(self.deduct_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.test_user.refresh_from_db()
        self.assertEqual(self.test_user.count, 900)
    
    def test_deduct_score_insufficient(self):
        """测试积分不足"""
        self.test_user.count = 50
        self.test_user.save()
        
        self.client.force_authenticate(user=self.test_user)
        data = {
            'amount': 100,
            'feature': 'EXTRACT',
        }
        response = self.client.post(self.deduct_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
    
    def test_deduct_score_allow_zero(self):
        """测试允许零余额扣除"""
        self.test_user.count = 50
        self.test_user.save()
        
        self.client.force_authenticate(user=self.test_user)
        data = {
            'amount': 100,
            'feature': 'EXTRACT',
            'allow_zero': True,
        }
        response = self.client.post(self.deduct_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.test_user.refresh_from_db()
        self.assertEqual(self.test_user.count, 0)
    
    def test_add_score_admin(self):
        """测试管理员增加积分"""
        self.client.force_authenticate(user=self.admin_user)
        data = {
            'username': 'testuser',
            'amount': 500,
            'feature': 'MANUAL_ADD',
        }
        response = self.client.post(self.add_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.test_user.refresh_from_db()
        self.assertEqual(self.test_user.count, 1500)
    
    def test_add_score_non_admin(self):
        """测试普通用户无法增加积分"""
        self.client.force_authenticate(user=self.test_user)
        data = {
            'username': 'testuser',
            'amount': 500,
            'feature': 'MANUAL_ADD',
        }
        response = self.client.post(self.add_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_score_audit_creation(self):
        """测试积分审计记录创建"""
        before_score = self.test_user.count
        success, after_score = ScoreManager.add_score('testuser', 200, 'RECHARGE')
        self.assertTrue(success)
        
        audit = ScoreAudit.objects.filter(username='testuser', feature='RECHARGE').first()
        self.assertIsNotNone(audit)
        self.assertEqual(audit.delta, 200)
        self.assertEqual(audit.before_score, before_score)
        self.assertEqual(audit.after_score, after_score)
    
    def test_score_manager_get_score(self):
        """测试获取用户积分"""
        score = ScoreManager.get_user_score('testuser')
        self.assertEqual(score, 1000)
        
        score = ScoreManager.get_user_score('nonexist')
        self.assertEqual(score, 0)
    
    def test_score_manager_check_score(self):
        """测试检查积分是否充足"""
        self.assertTrue(ScoreManager.check_score('testuser', 500))
        self.assertFalse(ScoreManager.check_score('testuser', 2000))
        self.assertFalse(ScoreManager.check_score('nonexist', 100))

