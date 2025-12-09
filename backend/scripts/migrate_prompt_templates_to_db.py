"""
将配置文件中的提示词模板迁移到数据库

注意：此脚本已废弃，因为所有提示词模板已迁移到数据库。
配置文件中的模板定义已被移除，所有模板现在都存储在数据库中。
如果需要管理模板，请使用 Django Admin 或 API。

运行方式: 
方法1: python manage.py shell
       >>> exec(open('scripts/migrate_prompt_templates_to_db.py', encoding='utf-8').read())
方法2: python manage.py shell
       >>> from scripts.migrate_prompt_templates_to_db import show_template_stats
       >>> show_template_stats()
"""
import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.ai.models import PromptTemplate


def show_template_stats():
    """显示当前数据库中的模板统计信息"""
    template_types = ['extract_basic', 'extract_premium', 'extract_advanced', 
                     'extract_enhanced', 'extract_comprehensive', 'seamless']
    
    print("\n此脚本已废弃！所有提示词模板已迁移到数据库。")
    print("\n当前数据库中的模板统计：")
    for template_type in template_types:
        count = PromptTemplate.objects.filter(
                template_type=template_type,
            is_active=True
        ).count()
        print(f"  {template_type}: {count} 个模板")


if __name__ == '__main__':
    migrate_templates()


