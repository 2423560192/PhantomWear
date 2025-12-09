#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建测试广告脚本
用于测试广告系统API
"""

import os
import sys
import django

# 设置Django环境
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.ads.models import Ad
from datetime import datetime

def create_test_ads():
    """创建测试广告"""
    print("正在创建测试广告...")
    
    # 创建首页横幅广告
    ad1, created = Ad.objects.get_or_create(
        title="测试广告 - 首页横幅",
        defaults={
            "description": "这是一个测试广告，用于测试广告系统API",
            "image_url": "https://via.placeholder.com/800x300?text=Home+Banner+Ad",
            "link_url": "https://example.com",
            "position": Ad.POSITION_HOME_BANNER,
            "status": Ad.STATUS_ACTIVE,
            "priority": 10
        }
    )
    if created:
        print(f"✓ 创建广告: {ad1.title} (ID: {ad1.id})")
    else:
        print(f"  广告已存在: {ad1.title} (ID: {ad1.id})")
    
    # 创建首页侧边栏广告
    ad2, created = Ad.objects.get_or_create(
        title="测试广告 - 首页侧边栏",
        defaults={
            "description": "首页侧边栏测试广告",
            "image_url": "https://via.placeholder.com/300x250?text=Home+Sidebar+Ad",
            "link_url": "https://example.com/sidebar",
            "position": Ad.POSITION_HOME_SIDEBAR,
            "status": Ad.STATUS_ACTIVE,
            "priority": 5
        }
    )
    if created:
        print(f"✓ 创建广告: {ad2.title} (ID: {ad2.id})")
    else:
        print(f"  广告已存在: {ad2.title} (ID: {ad2.id})")
    
    # 创建作品页侧边栏广告
    ad3, created = Ad.objects.get_or_create(
        title="测试广告 - 作品页侧边栏",
        defaults={
            "description": "作品页侧边栏测试广告",
            "image_url": "https://via.placeholder.com/300x250?text=Works+Sidebar+Ad",
            "link_url": "https://example.com/works",
            "position": Ad.POSITION_WORKS_SIDEBAR,
            "status": Ad.STATUS_ACTIVE,
            "priority": 3
        }
    )
    if created:
        print(f"✓ 创建广告: {ad3.title} (ID: {ad3.id})")
    else:
        print(f"  广告已存在: {ad3.title} (ID: {ad3.id})")
    
    print("\n测试广告创建完成！")
    return [ad1, ad2, ad3]

if __name__ == "__main__":
    create_test_ads()

