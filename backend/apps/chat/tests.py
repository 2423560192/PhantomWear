"""
聊天系统模块测试
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from channels.testing import ChannelsLiveServerTestCase
from apps.users.models import User
from .models import ChatRoom, ChatMessage, ChatForbiddenWord


class ChatSystemTestCase(TestCase):
    """聊天系统测试用例"""
    
    def setUp(self):
        """测试前准备"""
        self.client = APIClient()
        self.room_list_url = reverse('chat-room-list')
        
        # 创建测试用户
        self.test_user = User.objects.create_user(
            username='testuser',
            password='password123'
        )
        
        # 创建测试聊天室
        self.test_room = ChatRoom.objects.create(
            name='测试聊天室',
            description='这是一个测试聊天室',
            is_active=True,
            created_by=self.test_user
        )
    
    def test_room_list_authenticated(self):
        """测试获取聊天室列表（已登录）"""
        self.client.force_authenticate(user=self.test_user)
        response = self.client.get(self.room_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertGreater(len(response.data), 0)
    
    def test_room_list_unauthenticated(self):
        """测试获取聊天室列表（未登录）"""
        response = self.client.get(self.room_list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_room_messages_list(self):
        """测试获取聊天室消息列表"""
        # 创建一些消息
        ChatMessage.objects.create(
            room=self.test_room,
            user=self.test_user,
            content='测试消息1'
        )
        ChatMessage.objects.create(
            room=self.test_room,
            user=self.test_user,
            content='测试消息2'
        )
        
        self.client.force_authenticate(user=self.test_user)
        url = reverse('chat-message-list', kwargs={'pk': self.test_room.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertGreaterEqual(len(response.data), 2)
    
    def test_room_messages_limit(self):
        """测试限制消息数量"""
        # 创建多条消息
        for i in range(10):
            ChatMessage.objects.create(
                room=self.test_room,
                user=self.test_user,
                content=f'消息{i}'
            )
        
        self.client.force_authenticate(user=self.test_user)
        url = reverse('chat-message-list', kwargs={'pk': self.test_room.pk})
        response = self.client.get(url, {'limit': 5})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertLessEqual(len(response.data), 5)
    
    def test_room_messages_not_found(self):
        """测试聊天室不存在"""
        self.client.force_authenticate(user=self.test_user)
        url = reverse('chat-message-list', kwargs={'pk': 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_send_message_success(self):
        """测试发送消息成功"""
        self.client.force_authenticate(user=self.test_user)
        url = reverse('chat-send-message', kwargs={'pk': self.test_room.pk})
        data = {'content': '这是一条测试消息'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['success'])
        self.assertTrue(ChatMessage.objects.filter(
            room=self.test_room,
            user=self.test_user,
            content='这是一条测试消息'
        ).exists())

    def test_send_message_forbidden_word_masked(self):
        """测试发送包含违禁词的消息会被自动替换而非拦截"""
        ChatForbiddenWord.objects.create(word='非法词汇')
        self.client.force_authenticate(user=self.test_user)
        url = reverse('chat-send-message', kwargs={'pk': self.test_room.pk})
        data = {'content': '这里有非法词汇哦'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['success'])
        self.assertIn('warning', response.data)
        self.assertEqual(response.data['warning']['forbidden_words'], ['非法词汇'])
        masked_message = ChatMessage.objects.filter(
            room=self.test_room,
            user=self.test_user
        ).latest('id')
        self.assertEqual(masked_message.content, '这里有****哦')

    def test_forbidden_word_list_endpoint(self):
        """测试违禁词列表接口"""
        ChatForbiddenWord.objects.create(word='abc')
        ChatForbiddenWord.objects.create(word='xyz', is_active=False)
        self.client.force_authenticate(user=self.test_user)
        url = reverse('chat-forbidden-word-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('abc', response.data['data']['words'])
        self.assertNotIn('xyz', response.data['data']['words'])
    
    def test_send_message_empty(self):
        """测试发送空消息"""
        self.client.force_authenticate(user=self.test_user)
        url = reverse('chat-send-message', kwargs={'pk': self.test_room.pk})
        data = {'content': ''}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_send_message_too_long(self):
        """测试消息过长"""
        self.client.force_authenticate(user=self.test_user)
        url = reverse('chat-send-message', kwargs={'pk': self.test_room.pk})
        data = {'content': 'a' * 2001}  # 超过2000字符
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_send_message_room_not_found(self):
        """测试向不存在的聊天室发送消息"""
        self.client.force_authenticate(user=self.test_user)
        url = reverse('chat-send-message', kwargs={'pk': 99999})
        data = {'content': '测试消息'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_send_message_inactive_room(self):
        """测试向非活跃聊天室发送消息"""
        inactive_room = ChatRoom.objects.create(
            name='非活跃聊天室',
            is_active=False
        )
        
        self.client.force_authenticate(user=self.test_user)
        url = reverse('chat-send-message', kwargs={'pk': inactive_room.pk})
        data = {'content': '测试消息'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_message_serializer(self):
        """测试消息序列化器"""
        message = ChatMessage.objects.create(
            room=self.test_room,
            user=self.test_user,
            content='测试消息',
            message_type=ChatMessage.TYPE_TEXT
        )
        
        from .serializers import ChatMessageSerializer
        serializer = ChatMessageSerializer(message)
        self.assertEqual(serializer.data['content'], '测试消息')
        self.assertEqual(serializer.data['message_type'], 'text')
        self.assertIn('user', serializer.data)
    
    def test_room_serializer(self):
        """测试聊天室序列化器"""
        from .serializers import ChatRoomSerializer
        serializer = ChatRoomSerializer(self.test_room)
        self.assertEqual(serializer.data['name'], '测试聊天室')
        self.assertTrue(serializer.data['is_active'])



