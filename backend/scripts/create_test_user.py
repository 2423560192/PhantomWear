#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建测试用户脚本
用于测试积分系统API
"""

import os
import sys
import django

# 设置Django环境
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.users.models import User


def create_test_user(username: str = 'testuser', password: str = 'password123', 
                     initial_score: int = 1000):
    """
    创建测试用户
    
    Args:
        username: 用户名
        password: 密码
        initial_score: 初始积分
    """
    try:
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'password': password,
                'count': initial_score
            }
        )
        
        if created:
            user.set_password(password)
            user.save()
            print(f"✓ 创建测试用户: {username} (初始积分: {initial_score})")
        else:
            # 更新积分
            user.count = initial_score
            user.set_password(password)
            user.save()
            print(f"  测试用户已存在: {username} (已更新积分为: {initial_score})")
        
        print(f"  用户名: {username}")
        print(f"  密码: {password}")
        print(f"  当前积分: {user.count}")
        return user
    except Exception as e:
        print(f"✗ 创建测试用户失败: {e}")
        sys.exit(1)


def create_admin_user(username: str = 'admin', password: str = 'admin123'):
    """
    创建管理员用户
    
    Args:
        username: 用户名
        password: 密码
    """
    try:
        if User.objects.filter(username=username).exists():
            user = User.objects.get(username=username)
            user.is_staff = True
            user.is_superuser = True
            user.is_active = True  # 确保账户激活
            user.set_password(password)
            user.save()
            print(f"✓ 更新管理员用户: {username}")
        else:
            user = User.objects.create_superuser(
                username=username,
                password=password
            )
            user.is_active = True  # 确保账户激活
            user.save()
            print(f"✓ 创建管理员用户: {username}")
        
        print(f"  用户名: {username}")
        print(f"  密码: {password}")
        print(f"  是否员工: {user.is_staff}")
        print(f"  是否超级用户: {user.is_superuser}")
        print(f"  是否激活: {user.is_active}")
        return user
    except Exception as e:
        print(f"✗ 创建管理员用户失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="创建测试用户")
    parser.add_argument("--test-username", default="testuser", help="测试用户名")
    parser.add_argument("--test-password", default="password123", help="测试用户密码")
    parser.add_argument("--admin-username", default="admin", help="管理员用户名")
    parser.add_argument("--admin-password", default="admin123", help="管理员密码")
    parser.add_argument("--initial-score", type=int, default=1000, help="测试用户初始积分")
    
    args = parser.parse_args()
    
    print("正在创建测试用户...")
    print("=" * 60)
    create_test_user(args.test_username, args.test_password, args.initial_score)
    print()
    create_admin_user(args.admin_username, args.admin_password)
    print("\n测试用户创建完成！")

