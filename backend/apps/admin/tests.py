"""
管理员应用测试
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

User = get_user_model()


class AdminAPITestCase(TestCase):
    """管理员API测试"""
    
    def setUp(self):
        """设置测试数据"""
        # 创建普通用户
        self.normal_user = User.objects.create_user(
            username='normaluser',
            password='testpass123'
        )
        
        # 创建管理员用户
        self.admin_user = User.objects.create_user(
            username='adminuser',
            password='testpass123',
            is_staff=True
        )
        
        # 创建超级管理员
        self.superuser = User.objects.create_user(
            username='superuser',
            password='testpass123',
            is_staff=True,
            is_superuser=True
        )
        
        self.client = APIClient()
    
    def test_admin_permission(self):
        """测试管理员权限"""
        # 普通用户无法访问管理员API
        self.client.force_authenticate(user=self.normal_user)
        response = self.client.get('/api/admin/users/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # 管理员可以访问
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get('/api/admin/users/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_set_staff_permission(self):
        """测试设置管理员权限"""
        # 普通管理员无法设置管理员
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.post(
            f'/api/admin/users/{self.normal_user.username}/set_staff/',
            {'is_staff': True}
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # 超级管理员可以设置
        self.client.force_authenticate(user=self.superuser)
        response = self.client.post(
            f'/api/admin/users/{self.normal_user.username}/set_staff/',
            {'is_staff': True}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.normal_user.refresh_from_db()
        self.assertTrue(self.normal_user.is_staff)

