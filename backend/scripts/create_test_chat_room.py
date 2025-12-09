#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建测试聊天室脚本
"""

import os
import sys
import django

# 设置Django环境
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.chat.models import ChatRoom
from apps.users.models import User


def create_test_chat_room(name: str = '测试聊天室', description: str = '这是一个测试聊天室', 
                          username: str = 'testuser'):
    """
    创建测试聊天室
    
    Args:
        name: 聊天室名称
        description: 聊天室描述
        username: 创建者用户名
    """
    try:
        # 获取或创建用户
        user, _ = User.objects.get_or_create(
            username=username,
            defaults={'password': 'password123'}
        )
        if not user.password.startswith('pbkdf2'):  # 如果密码未加密
            user.set_password('password123')
            user.save()
        
        # 创建聊天室
        room, created = ChatRoom.objects.get_or_create(
            name=name,
            defaults={
                'description': description,
                'is_active': True,
                'created_by': user
            }
        )
        
        if created:
            print(f"✓ 创建测试聊天室: {name} (ID: {room.id})")
        else:
            print(f"  测试聊天室已存在: {name} (ID: {room.id})")
        
        print(f"  聊天室ID: {room.id}")
        print(f"  聊天室名称: {room.name}")
        print(f"  聊天室描述: {room.description}")
        print(f"  是否启用: {room.is_active}")
        print(f"  创建者: {room.created_by.username if room.created_by else 'None'}")
        return room
    except Exception as e:
        print(f"✗ 创建测试聊天室失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="创建测试聊天室")
    parser.add_argument("--name", default="测试聊天室", help="聊天室名称")
    parser.add_argument("--description", default="这是一个测试聊天室", help="聊天室描述")
    parser.add_argument("--username", default="testuser", help="创建者用户名")
    
    args = parser.parse_args()
    
    print("正在创建测试聊天室...")
    print("=" * 60)
    create_test_chat_room(args.name, args.description, args.username)
    print("\n测试聊天室创建完成！")

