"""
交易系统模块测试
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.db import transaction
from apps.users.models import User
from apps.works.models import Work
from apps.scores.models import ScoreManager
from .models import WorkPurchase


class TransactionSystemTestCase(TestCase):
    """交易系统测试用例"""
    
    def setUp(self):
        """测试前准备"""
        self.client = APIClient()
        self.purchase_url = reverse('work-purchase')
        self.history_url = reverse('purchase-history')
        self.earnings_url = reverse('creator-earnings')
        
        # 创建买家用户
        self.buyer = User.objects.create_user(
            username='buyer',
            password='password123'
        )
        self.buyer.count = 1000
        self.buyer.save()
        
        # 创建创作者用户
        self.creator = User.objects.create_user(
            username='creator',
            password='password123'
        )
        
        # 创建测试作品
        self.free_work = Work.objects.create(
            user=self.creator,
            title='免费作品',
            cover_url='https://example.com/cover.jpg',
            file_url='https://example.com/file.jpg',
            price=0,
            status=Work.STATUS_APPROVED,
            visibility=Work.VISIBILITY_PUBLIC
        )
        
        self.paid_work = Work.objects.create(
            user=self.creator,
            title='付费作品',
            cover_url='https://example.com/cover2.jpg',
            file_url='https://example.com/file2.jpg',
            price=100,
            status=Work.STATUS_APPROVED,
            visibility=Work.VISIBILITY_PUBLIC
        )
    
    def test_purchase_free_work(self):
        """测试购买免费作品"""
        self.client.force_authenticate(user=self.buyer)
        data = {'work_id': self.free_work.pk}
        response = self.client.post(self.purchase_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertTrue(WorkPurchase.objects.filter(work=self.free_work, buyer=self.buyer).exists())
    
    def test_purchase_paid_work_success(self):
        """测试购买付费作品成功"""
        self.client.force_authenticate(user=self.buyer)
        data = {'work_id': self.paid_work.pk}
        response = self.client.post(self.purchase_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        
        # 验证积分扣除
        self.buyer.refresh_from_db()
        self.assertEqual(self.buyer.count, 900)
        
        # 验证创作者分成
        self.creator.refresh_from_db()
        self.assertEqual(self.creator.count, 70)  # 100 * 0.7 = 70
        
        # 验证购买记录
        purchase = WorkPurchase.objects.get(work=self.paid_work, buyer=self.buyer)
        self.assertEqual(purchase.creator_share, 70)
        self.assertEqual(purchase.platform_share, 30)
        
        # 验证作品购买数增加
        self.paid_work.refresh_from_db()
        self.assertEqual(self.paid_work.purchase_count, 1)
    
    def test_purchase_paid_work_insufficient_score(self):
        """测试积分不足购买"""
        self.buyer.count = 50
        self.buyer.save()
        
        self.client.force_authenticate(user=self.buyer)
        data = {'work_id': self.paid_work.pk}
        response = self.client.post(self.purchase_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn('积分不足', response.data['message'])
    
    def test_purchase_own_work(self):
        """测试购买自己的作品"""
        self.client.force_authenticate(user=self.creator)
        data = {'work_id': self.paid_work.pk}
        response = self.client.post(self.purchase_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn('不能购买自己的作品', str(response.data))
    
    def test_purchase_already_purchased(self):
        """测试重复购买（幂等性）"""
        # 先购买一次
        WorkPurchase.objects.create(
            order_no='T123456',
            work=self.paid_work,
            buyer=self.buyer,
            creator=self.creator,
            price=100,
            creator_share=70,
            platform_share=30
        )
        
        self.client.force_authenticate(user=self.buyer)
        data = {'work_id': self.paid_work.pk}
        response = self.client.post(self.purchase_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('已购买', response.data['message'])
    
    def test_purchase_history(self):
        """测试购买历史查询"""
        # 创建购买记录
        WorkPurchase.objects.create(
            order_no='T123456',
            work=self.paid_work,
            buyer=self.buyer,
            creator=self.creator,
            price=100,
            creator_share=70,
            platform_share=30
        )
        
        self.client.force_authenticate(user=self.buyer)
        response = self.client.get(self.history_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        purchases = response.data if isinstance(response.data, list) else response.data.get('results', [])
        self.assertGreater(len(purchases), 0)
    
    def test_purchase_status_purchased(self):
        """测试查询已购买状态"""
        WorkPurchase.objects.create(
            order_no='T123456',
            work=self.paid_work,
            buyer=self.buyer,
            creator=self.creator,
            price=100,
            creator_share=70,
            platform_share=30
        )
        
        self.client.force_authenticate(user=self.buyer)
        url = reverse('purchase-status', kwargs={'work_id': self.paid_work.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['data']['purchased'])
    
    def test_purchase_status_not_purchased(self):
        """测试查询未购买状态"""
        self.client.force_authenticate(user=self.buyer)
        url = reverse('purchase-status', kwargs={'work_id': self.paid_work.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['data']['purchased'])
    
    def test_creator_earnings(self):
        """测试创作者收益统计"""
        # 创建多个购买记录
        WorkPurchase.objects.create(
            order_no='T123456',
            work=self.paid_work,
            buyer=self.buyer,
            creator=self.creator,
            price=100,
            creator_share=70,
            platform_share=30
        )
        
        another_work = Work.objects.create(
            user=self.creator,
            title='另一个作品',
            cover_url='https://example.com/cover3.jpg',
            file_url='https://example.com/file3.jpg',
            price=200,
            status=Work.STATUS_APPROVED,
            visibility=Work.VISIBILITY_PUBLIC
        )
        
        WorkPurchase.objects.create(
            order_no='T123457',
            work=another_work,
            buyer=self.buyer,
            creator=self.creator,
            price=200,
            creator_share=140,
            platform_share=60
        )
        
        self.client.force_authenticate(user=self.creator)
        response = self.client.get(self.earnings_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['data']['total_earnings'], 210)  # 70 + 140
        self.assertEqual(response.data['data']['total_orders'], 2)
        self.assertIn('chart', response.data['data'])
        self.assertIn('top_works', response.data['data'])
    
    def test_split_amount_calculation(self):
        """测试分成计算"""
        creator_share, platform_share = WorkPurchase.split_amount(100)
        self.assertEqual(creator_share, 70)
        self.assertEqual(platform_share, 30)
        self.assertEqual(creator_share + platform_share, 100)
        
        # 测试奇数金额
        creator_share, platform_share = WorkPurchase.split_amount(101)
        self.assertEqual(creator_share + platform_share, 101)



