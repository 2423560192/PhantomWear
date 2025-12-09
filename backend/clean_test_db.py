#!/usr/bin/env python
"""
清理测试数据库脚本
用于删除Django测试数据库，解决测试数据库已存在的问题
"""
import os
import sys
import django
import MySQLdb
from django.conf import settings

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()


def drop_test_database():
    """删除测试数据库"""
    db_config = settings.DATABASES['default']
    test_db_name = f"test_{db_config['NAME']}"
    
    print(f"正在删除测试数据库: {test_db_name}")
    
    try:
        # 连接到MySQL服务器（不指定数据库）
        connection = MySQLdb.connect(
            host=db_config['HOST'],
            port=int(db_config['PORT']),
            user=db_config['USER'],
            passwd=db_config['PASSWORD'],
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        # 删除数据库
        cursor.execute(f"DROP DATABASE IF EXISTS `{test_db_name}`")
        connection.commit()
        
        print(f"✅ 成功删除测试数据库: {test_db_name}")
        
        cursor.close()
        connection.close()
        
        return True
        
    except MySQLdb.Error as e:
        print(f"❌ 删除测试数据库失败: {e}")
        print(f"   请手动删除数据库: {test_db_name}")
        return False
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return False


if __name__ == '__main__':
    print("=" * 50)
    print("Django 测试数据库清理工具")
    print("=" * 50)
    print()
    
    if len(sys.argv) > 1 and sys.argv[1] == '--yes':
        drop_test_database()
    else:
        print("此脚本将删除测试数据库。")
        print("使用方法:")
        print("  python clean_test_db.py --yes")
        print()
        print("或者手动删除数据库:")
        db_config = settings.DATABASES['default']
        test_db_name = f"test_{db_config['NAME']}"
        print(f"  DROP DATABASE IF EXISTS `{test_db_name}`;")


