"""
AI功能模块测试
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.core.files.uploadedfile import SimpleUploadedFile
from unittest.mock import patch, MagicMock
from apps.users.models import User
from apps.scores.models import ScoreManager


class AIServiceTestCase(TestCase):
    """AI功能测试用例"""
    
    def setUp(self):
        """测试前准备"""
        self.client = APIClient()
        self.extract_basic_url = reverse('ai-extract-basic')
        self.extract_premium_url = reverse('ai-extract-premium')
        self.extract_enhanced_url = reverse('ai-extract-enhanced')
        self.seamless_url = reverse('ai-seamless')
        self.vectorize_url = reverse('ai-vectorize')
        self.repaint_url = reverse('ai-repaint')
        
        # 创建测试用户
        self.test_user = User.objects.create_user(
            username='testuser',
            password='password123'
        )
        self.test_user.count = 10000
        self.test_user.save()
        
        # 创建测试图片
        self.test_image = SimpleUploadedFile(
            "test_image.jpg",
            b"file_content",
            content_type="image/jpeg"
        )
    
    @patch('apps.ai.services.call_extract_basic_service')
    def test_extract_basic_success(self, mock_service):
        """测试普通版AI提取成功"""
        mock_service.return_value = (True, {
            'success': True,
            'output_path': '/path/to/output.png',
            'backup_path': '/path/to/backup.png',
            'message': '处理完成'
        })
        
        self.client.force_authenticate(user=self.test_user)
        data = {
            'image_file': self.test_image,
            'prompt': '提取图案',
        }
        response = self.client.post(self.extract_basic_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        
        # 验证积分扣除
        self.test_user.refresh_from_db()
        self.assertLess(self.test_user.count, 10000)
    
    def test_extract_basic_no_image(self):
        """测试未上传图片"""
        self.client.force_authenticate(user=self.test_user)
        data = {'prompt': '提取图案'}
        response = self.client.post(self.extract_basic_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
    
    def test_extract_basic_insufficient_score(self):
        """测试积分不足"""
        self.test_user.count = 0
        self.test_user.save()
        
        self.client.force_authenticate(user=self.test_user)
        data = {
            'image_file': self.test_image,
            'prompt': '提取图案',
        }
        response = self.client.post(self.extract_basic_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn('积分不足', response.data['message'])
    
    @patch('apps.ai.services.call_extract_premium_service')
    def test_extract_premium_success(self, mock_service):
        """测试进阶版AI提取成功"""
        mock_service.return_value = (True, {
            'success': True,
            'output_paths': ['/path/to/output1.png', '/path/to/output2.png'],
            'backup_path': '/path/to/backup.png',
            'message': '处理完成'
        })
        
        self.client.force_authenticate(user=self.test_user)
        data = {
            'image_file': self.test_image,
            'prompt': '提取图案',
            'count': 2,
        }
        response = self.client.post(self.extract_premium_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
    
    def test_extract_premium_invalid_count(self):
        """测试生成数量错误"""
        self.client.force_authenticate(user=self.test_user)
        data = {
            'image_file': self.test_image,
            'count': 3,  # 只能是1、2或4
        }
        response = self.client.post(self.extract_premium_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
    
    @patch('apps.ai.services.call_extract_enhanced_service')
    def test_extract_enhanced_success(self, mock_service):
        """测试增强版AI提取成功"""
        mock_service.return_value = (True, {
            'success': True,
            'output_path': '/path/to/output.png',
            'message': '处理完成'
        })
        
        self.client.force_authenticate(user=self.test_user)
        data = {
            'image_file': self.test_image,
            'prompt': '提取图案',
        }
        response = self.client.post(self.extract_enhanced_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
    
    @patch('apps.ai.services.call_seamless_service')
    def test_seamless_success(self, mock_service):
        """测试AI接回位成功"""
        mock_service.return_value = (True, {
            'success': True,
            'output_path': '/path/to/output.png',
            'message': '处理完成'
        })
        
        self.client.force_authenticate(user=self.test_user)
        data = {
            'image_file': self.test_image,
            'prompt': '接回位',
        }
        response = self.client.post(self.seamless_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
    
    @patch('apps.ai.services.call_vectorize_service')
    def test_vectorize_success(self, mock_service):
        """测试AI矢量化成功"""
        mock_service.return_value = (True, {
            'success': True,
            'output_path': '/path/to/output.eps',
            'message': '处理完成'
        })
        
        self.client.force_authenticate(user=self.test_user)
        data = {'image_file': self.test_image}
        response = self.client.post(self.vectorize_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
    
    @patch('apps.ai.services.call_repaint_service')
    def test_repaint_success(self, mock_service):
        """测试AI重绘成功"""
        mock_service.return_value = (True, {
            'success': True,
            'output_path': '/path/to/output.png',
            'message': '处理完成'
        })
        
        self.client.force_authenticate(user=self.test_user)
        data = {
            'image_file': self.test_image,
            'params': {},
        }
        response = self.client.post(self.repaint_url, data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])



