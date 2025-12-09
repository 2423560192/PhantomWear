"""
AI模块序列化器
"""
from rest_framework import serializers
from .models import PromptTemplate


class PromptTemplateSerializer(serializers.ModelSerializer):
    """提示词模板序列化器"""
    template_type_display = serializers.CharField(source='get_template_type_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True, allow_null=True)
    
    class Meta:
        model = PromptTemplate
        fields = [
            'id',
            'name',
            'template_type',
            'template_type_display',
            'prompt',
            'description',
            'is_default',
            'is_active',
            'is_visible_to_frontend',
            'order',
            'created_at',
            'updated_at',
            'created_by',
            'created_by_name',
        ]
        read_only_fields = ['created_at', 'updated_at', 'created_by']
    
    def validate(self, attrs):
        # 验证默认模板的唯一性（在保存时会处理，这里先检查）
        if attrs.get('is_default') and self.instance:
            # 更新时检查
            if PromptTemplate.objects.filter(
                template_type=attrs.get('template_type', self.instance.template_type),
                is_default=True
            ).exclude(pk=self.instance.pk).exists():
                raise serializers.ValidationError({
                    'is_default': '该类型已有默认模板，请先取消其他模板的默认设置'
                })
        elif attrs.get('is_default'):
            # 创建时检查
            if PromptTemplate.objects.filter(
                template_type=attrs['template_type'],
                is_default=True
            ).exists():
                raise serializers.ValidationError({
                    'is_default': '该类型已有默认模板，请先取消其他模板的默认设置'
                })
        return attrs


class PromptTemplateListSerializer(serializers.ModelSerializer):
    """提示词模板列表序列化器（简化版，用于前端获取）"""
    
    class Meta:
        model = PromptTemplate
        fields = ['name']


class PromptTemplateNameSerializer(serializers.Serializer):
    """仅返回模板名称的序列化器"""
    template_names = serializers.ListField(
        child=serializers.CharField(),
        help_text='模板名称列表'
    )



