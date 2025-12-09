"""
广告系统模块测试
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from apps.users.models import User
from .models import Ad


class AdSystemTestCase(TestCase):
    """广告系统测试用例"""
    
    def setUp(self):
        """测试前准备"""
        self.client = APIClient()
        self.ad_list_url = reverse('ad-list')
        self.admin_ad_list_url = reverse('admin-ad-list')
        
        # 创建测试用户
        self.test_user = User.objects.create_user(
            username='testuser',
            password='password123'
        )
        
        # 创建管理员用户
        self.admin_user = User.objects.create_user(
            username='admin',
            password='admin123'
        )
        self.admin_user.is_staff = True
        self.admin_user.is_superuser = True
        self.admin_user.save()
        
        # 创建测试广告
        self.active_ad = Ad.objects.create(
            title='活跃广告',
            description='这是一个活跃的广告',
            image_url='https://example.com/ad1.jpg',
            link_url='https://example.com/link1',
            position=Ad.POSITION_HOME_BANNER,
            status=Ad.STATUS_ACTIVE,
            priority=10
        )
        
        self.paused_ad = Ad.objects.create(
            title='暂停广告',
            description='这是一个暂停的广告',
            image_url='https://example.com/ad2.jpg',
            link_url='https://example.com/link2',
            position=Ad.POSITION_HOME_BANNER,
            status=Ad.STATUS_PAUSED,
            priority=5
        )
        
        self.draft_ad = Ad.objects.create(
            title='草稿广告',
            description='这是一个草稿广告',
            image_url='https://example.com/ad3.jpg',
            position=Ad.POSITION_HOME_SIDEBAR,
            status=Ad.STATUS_DRAFT,
            priority=1
        )
    
    def test_ad_list_public(self):
        """测试获取广告列表（公开接口）"""
        response = self.client.get(self.ad_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ads = response.data if isinstance(response.data, list) else response.data.get('results', [])
        # 应该只返回活跃的广告
        self.assertTrue(all(ad['id'] == self.active_ad.id for ad in ads))
    
    def test_ad_list_with_position(self):
        """测试按位置筛选广告"""
        response = self.client.get(self.ad_list_url, {'position': Ad.POSITION_HOME_BANNER})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ads = response.data if isinstance(response.data, list) else response.data.get('results', [])
        self.assertTrue(all(ad['position'] == Ad.POSITION_HOME_BANNER for ad in ads))
    
    def test_ad_list_with_limit(self):
        """测试限制广告数量"""
        # 创建更多活跃广告
        for i in range(5):
            Ad.objects.create(
                title=f'广告{i}',
                image_url=f'https://example.com/ad{i}.jpg',
                position=Ad.POSITION_HOME_BANNER,
                status=Ad.STATUS_ACTIVE
            )
        
        response = self.client.get(self.ad_list_url, {'limit': 3})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ads = response.data if isinstance(response.data, list) else response.data.get('results', [])
        self.assertLessEqual(len(ads), 3)
    
    def test_ad_list_impressions_increase(self):
        """测试广告曝光量增加"""
        initial_impressions = self.active_ad.impressions
        response = self.client.get(self.ad_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.active_ad.refresh_from_db()
        self.assertGreater(self.active_ad.impressions, initial_impressions)
    
    def test_ad_click_success(self):
        """测试广告点击"""
        initial_clicks = self.active_ad.clicks
        url = reverse('ad-click', kwargs={'pk': self.active_ad.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('link_url', response.data['data'])
        
        # 验证点击量增加
        self.active_ad.refresh_from_db()
        self.assertEqual(self.active_ad.clicks, initial_clicks + 1)
        self.assertIsNotNone(self.active_ad.last_click_at)
    
    def test_ad_click_not_found(self):
        """测试广告不存在"""
        url = reverse('ad-click', kwargs={'pk': 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_admin_ad_list(self):
        """测试管理员获取广告列表"""
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get(self.admin_ad_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ads = response.data if isinstance(response.data, list) else response.data.get('results', [])
        self.assertGreater(len(ads), 0)
    
    def test_admin_ad_list_non_admin(self):
        """测试普通用户无法访问管理接口"""
        self.client.force_authenticate(user=self.test_user)
        response = self.client.get(self.admin_ad_list_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_admin_create_ad(self):
        """测试管理员创建广告"""
        self.client.force_authenticate(user=self.admin_user)
        data = {
            'title': '新广告',
            'description': '这是一个新广告',
            'image_url': 'https://example.com/new_ad.jpg',
            'link_url': 'https://example.com/new_link',
            'position': Ad.POSITION_HOME_BANNER,
            'status': Ad.STATUS_ACTIVE,
            'priority': 10
        }
        response = self.client.post(self.admin_ad_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Ad.objects.filter(title='新广告').exists())
    
    def test_admin_update_ad(self):
        """测试管理员更新广告"""
        self.client.force_authenticate(user=self.admin_user)
        url = reverse('admin-ad-detail', kwargs={'pk': self.active_ad.pk})
        data = {'title': '更新后的标题'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.active_ad.refresh_from_db()
        self.assertEqual(self.active_ad.title, '更新后的标题')
    
    def test_admin_delete_ad(self):
        """测试管理员删除广告"""
        self.client.force_authenticate(user=self.admin_user)
        url = reverse('admin-ad-detail', kwargs={'pk': self.active_ad.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Ad.objects.filter(pk=self.active_ad.pk).exists())
    
    def test_ad_is_active_property(self):
        """测试广告is_active属性"""
        # 活跃广告
        self.assertTrue(self.active_ad.is_active)
        
        # 暂停广告
        self.assertFalse(self.paused_ad.is_active)
        
        # 草稿广告
        self.assertFalse(self.draft_ad.is_active)
        
        # 测试时间范围
        time_range_ad = Ad.objects.create(
            title='时间范围广告',
            image_url='https://example.com/ad4.jpg',
            position=Ad.POSITION_HOME_BANNER,
            status=Ad.STATUS_ACTIVE,
            start_time=timezone.now() + timedelta(days=1),  # 未来开始
            end_time=timezone.now() + timedelta(days=2)
        )
        self.assertFalse(time_range_ad.is_active)
        
        # 已过期广告
        expired_ad = Ad.objects.create(
            title='过期广告',
            image_url='https://example.com/ad5.jpg',
            position=Ad.POSITION_HOME_BANNER,
            status=Ad.STATUS_ACTIVE,
            start_time=timezone.now() - timedelta(days=2),
            end_time=timezone.now() - timedelta(days=1)  # 已过期
        )
        self.assertFalse(expired_ad.is_active)
    
    def test_admin_ad_list_with_filters(self):
        """测试管理员广告列表筛选"""
        self.client.force_authenticate(user=self.admin_user)
        
        # 按位置筛选
        response = self.client.get(self.admin_ad_list_url, {'position': Ad.POSITION_HOME_BANNER})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # 按状态筛选
        response = self.client.get(self.admin_ad_list_url, {'status': Ad.STATUS_ACTIVE})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

