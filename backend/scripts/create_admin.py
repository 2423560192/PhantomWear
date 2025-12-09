#!/usr/bin/env python3
"""
创建管理员用户脚本
"""
import os
import sys
import django

# 添加项目路径（backend目录）
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, backend_dir)

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.users.models import User


def create_admin_user(username: str = 'admin', password: str = 'admin123'):
    """
    创建管理员用户
    
    Args:
        username: 用户名，默认为 'admin'
        password: 密码，默认为 'admin123'
    """
    try:
        # 检查用户是否已存在
        if User.objects.filter(username=username).exists():
            print(f"用户 '{username}' 已存在，正在更新为管理员...")
            user = User.objects.get(username=username)
            user.is_staff = True
            user.is_superuser = True
            user.set_password(password)
            user.save()
            print(f"✓ 已更新用户 '{username}' 为管理员")
        else:
            # 创建新管理员用户
            user = User.objects.create_superuser(
                username=username,
                password=password
            )
            print(f"✓ 成功创建管理员用户: {username}")
        
        print(f"  用户名: {username}")
        print(f"  密码: {password}")
        print(f"  是否员工: {user.is_staff}")
        print(f"  是否超级用户: {user.is_superuser}")
        
        return user
    except Exception as e:
        print(f"✗ 创建管理员用户失败: {e}")
        sys.exit(1)


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='创建管理员用户')
    parser.add_argument('--username', '-u', default='admin', help='管理员用户名（默认: admin）')
    parser.add_argument('--password', '-p', default='admin123', help='管理员密码（默认: admin123）')
    
    args = parser.parse_args()
    
    create_admin_user(args.username, args.password)

