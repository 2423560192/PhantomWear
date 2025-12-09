"""
作品系统模块测试
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from apps.users.models import User
from .models import Work, WorkLike, WorkFavorite


class WorkSystemTestCase(TestCase):
    """作品系统测试用例"""
    
    def setUp(self):
        """测试前准备"""
        self.client = APIClient()
        self.work_list_url = reverse('work-list')
        self.my_work_list_url = reverse('work-mine')
        
        # 创建测试用户
        self.test_user = User.objects.create_user(
            username='testuser',
            password='password123'
        )
        
        # 创建创作者用户
        self.creator_user = User.objects.create_user(
            username='creator',
            password='password123'
        )
        
        # 创建测试作品
        self.free_work = Work.objects.create(
            user=self.creator_user,
            title='免费作品',
            description='这是一个免费作品',
            cover_url='https://example.com/cover.jpg',
            file_url='https://example.com/file.jpg',
            price=0,
            status=Work.STATUS_APPROVED,
            visibility=Work.VISIBILITY_PUBLIC
        )
        
        self.paid_work = Work.objects.create(
            user=self.creator_user,
            title='付费作品',
            description='这是一个付费作品',
            cover_url='https://example.com/cover2.jpg',
            file_url='https://example.com/file2.jpg',
            price=100,
            status=Work.STATUS_APPROVED,
            visibility=Work.VISIBILITY_PUBLIC
        )
        
        self.private_work = Work.objects.create(
            user=self.creator_user,
            title='私密作品',
            description='这是一个私密作品',
            cover_url='https://example.com/cover3.jpg',
            file_url='https://example.com/file3.jpg',
            price=0,
            status=Work.STATUS_APPROVED,
            visibility=Work.VISIBILITY_PRIVATE
        )
        
        self.pending_work = Work.objects.create(
            user=self.creator_user,
            title='待审核作品',
            description='这是一个待审核作品',
            cover_url='https://example.com/cover4.jpg',
            price=0,
            status=Work.STATUS_PENDING,
            visibility=Work.VISIBILITY_PUBLIC
        )
    
    def test_work_list_public(self):
        """测试获取公开作品列表"""
        response = self.client.get(self.work_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # 应该只返回已审核的公开作品
        works = response.data if isinstance(response.data, list) else response.data.get('results', [])
        self.assertGreater(len(works), 0)
    
    def test_work_list_with_filter(self):
        """测试作品列表筛选"""
        response = self.client.get(self.work_list_url, {'category': 'test'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_work_list_search(self):
        """测试作品搜索"""
        response = self.client.get(self.work_list_url, {'search': '免费'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_create_work_success(self):
        """测试创建作品成功"""
        self.client.force_authenticate(user=self.test_user)
        data = {
            'title': '新作品',
            'description': '这是一个新作品',
            'cover_url': 'https://example.com/new_cover.jpg',
            'file_url': 'https://example.com/new_file.jpg',
            'price': 50,
            'category': 'test',
            'tags': ['tag1', 'tag2'],
        }
        response = self.client.post(self.work_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Work.objects.filter(title='新作品').exists())
    
    def test_create_work_unauthenticated(self):
        """测试未登录用户创建作品"""
        data = {
            'title': '新作品',
            'description': '这是一个新作品',
            'cover_url': 'https://example.com/new_cover.jpg',
        }
        response = self.client.post(self.work_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_work_detail_public(self):
        """测试查看公开作品详情"""
        url = reverse('work-detail', kwargs={'pk': self.free_work.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], '免费作品')
    
    def test_work_detail_private(self):
        """测试查看私密作品（非作者）"""
        url = reverse('work-detail', kwargs={'pk': self.private_work.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_work_detail_private_owner(self):
        """测试查看自己的私密作品"""
        self.client.force_authenticate(user=self.creator_user)
        url = reverse('work-detail', kwargs={'pk': self.private_work.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_work_detail_pending(self):
        """测试查看待审核作品（非作者）"""
        url = reverse('work-detail', kwargs={'pk': self.pending_work.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_work_detail_view_count(self):
        """测试作品浏览量增加"""
        initial_count = self.free_work.view_count
        url = reverse('work-detail', kwargs={'pk': self.free_work.pk})
        self.client.get(url)
        self.free_work.refresh_from_db()
        self.assertEqual(self.free_work.view_count, initial_count + 1)
    
    def test_update_work_owner(self):
        """测试作者更新作品"""
        self.client.force_authenticate(user=self.creator_user)
        url = reverse('work-detail', kwargs={'pk': self.free_work.pk})
        data = {'title': '更新后的标题'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.free_work.refresh_from_db()
        self.assertEqual(self.free_work.title, '更新后的标题')
    
    def test_update_work_non_owner(self):
        """测试非作者更新作品"""
        self.client.force_authenticate(user=self.test_user)
        url = reverse('work-detail', kwargs={'pk': self.free_work.pk})
        data = {'title': '更新后的标题'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_delete_work_owner(self):
        """测试作者删除作品"""
        self.client.force_authenticate(user=self.creator_user)
        url = reverse('work-detail', kwargs={'pk': self.free_work.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Work.objects.filter(pk=self.free_work.pk).exists())
    
    def test_work_like_success(self):
        """测试点赞作品"""
        self.client.force_authenticate(user=self.test_user)
        url = reverse('work-like', kwargs={'pk': self.free_work.pk})
        data = {'action': 'like'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertTrue(WorkLike.objects.filter(work=self.free_work, user=self.test_user).exists())
        self.free_work.refresh_from_db()
        self.assertEqual(self.free_work.likes_count, 1)
    
    def test_work_unlike_success(self):
        """测试取消点赞"""
        # 先点赞
        WorkLike.objects.create(work=self.free_work, user=self.test_user)
        self.free_work.likes_count = 1
        self.free_work.save()
        
        self.client.force_authenticate(user=self.test_user)
        url = reverse('work-like', kwargs={'pk': self.free_work.pk})
        data = {'action': 'unlike'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(WorkLike.objects.filter(work=self.free_work, user=self.test_user).exists())
        self.free_work.refresh_from_db()
        self.assertEqual(self.free_work.likes_count, 0)
    
    def test_work_favorite_success(self):
        """测试收藏作品"""
        self.client.force_authenticate(user=self.test_user)
        url = reverse('work-favorite', kwargs={'pk': self.free_work.pk})
        data = {'action': 'favorite'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertTrue(WorkFavorite.objects.filter(work=self.free_work, user=self.test_user).exists())
    
    def test_work_unfavorite_success(self):
        """测试取消收藏"""
        # 先收藏
        WorkFavorite.objects.create(work=self.free_work, user=self.test_user)
        self.free_work.favorites_count = 1
        self.free_work.save()
        
        self.client.force_authenticate(user=self.test_user)
        url = reverse('work-favorite', kwargs={'pk': self.free_work.pk})
        data = {'action': 'unfavorite'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(WorkFavorite.objects.filter(work=self.free_work, user=self.test_user).exists())
    
    def test_my_work_list(self):
        """测试获取自己的作品列表"""
        self.client.force_authenticate(user=self.creator_user)
        response = self.client.get(self.my_work_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        works = response.data if isinstance(response.data, list) else response.data.get('results', [])
        self.assertGreater(len(works), 0)
    
    def test_work_like_list(self):
        """测试获取作品点赞列表"""
        WorkLike.objects.create(work=self.free_work, user=self.test_user)
        url = reverse('work-like-list', kwargs={'pk': self.free_work.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data), 0)
    
    def test_work_favorite_list(self):
        """测试获取作品收藏列表"""
        WorkFavorite.objects.create(work=self.free_work, user=self.test_user)
        url = reverse('work-favorite-user-list', kwargs={'pk': self.free_work.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data), 0)



