from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('ai', '0004_alter_aitask_task_type'),
    ]

    operations = [
        migrations.CreateModel(
            name='PromptTemplate',
            fields=[
                ('id', models.BigAutoField(primary_key=True, serialize=False)),
                ('name', models.CharField(db_index=True, max_length=100, verbose_name='模板名称')),
                ('template_type', models.CharField(choices=[('extract_basic', '普通版提取'), ('extract_premium', '进阶版提取'), ('extract_enhanced', '增强版提取'), ('extract_advanced', '进阶版Pro提取'), ('seamless', '接回位')], db_index=True, max_length=50, verbose_name='模板类型')),
                ('prompt', models.TextField(verbose_name='提示词内容')),
                ('description', models.CharField(blank=True, max_length=255, verbose_name='描述')),
                ('is_default', models.BooleanField(default=False, help_text='每个类型只能有一个默认模板', verbose_name='是否默认')),
                ('is_active', models.BooleanField(db_index=True, default=True, verbose_name='是否启用')),
                ('order', models.IntegerField(default=0, help_text='数字越小越靠前', verbose_name='排序')),
                ('created_at', models.DateTimeField(default=django.utils.timezone.now, verbose_name='创建时间')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='更新时间')),
                ('created_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='created_prompt_templates', to=settings.AUTH_USER_MODEL, verbose_name='创建人')),
            ],
            options={
                'db_table': 'prompt_templates',
                'ordering': ['template_type', 'order', 'name'],
                'verbose_name': '提示词模板',
                'verbose_name_plural': '提示词模板',
                'unique_together': {('template_type', 'name')},
                'indexes': [
                    models.Index(fields=['template_type', 'is_active', 'order'], name='idx_pt_type_active_order'),
                    models.Index(fields=['template_type', 'is_default'], name='idx_pt_type_default'),
                ],
            },
        ),
    ]
