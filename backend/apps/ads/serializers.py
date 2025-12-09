"""
广告序列化器
"""
from rest_framework import serializers
from django.utils import timezone

from .models import Ad


class AdSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ad
        fields = [
            'id',
            'title',
            'description',
            'image_url',
            'link_url',
            'position',
            'priority',
        ]
        read_only_fields = fields


class AdAdminSerializer(serializers.ModelSerializer):
    is_active = serializers.SerializerMethodField()

    class Meta:
        model = Ad
        fields = [
            'id',
            'title',
            'description',
            'image_url',
            'link_url',
            'position',
            'status',
            'priority',
            'start_time',
            'end_time',
            'impressions',
            'clicks',
            'last_click_at',
            'created_at',
            'updated_at',
            'is_active',
        ]
        read_only_fields = ['impressions', 'clicks', 'last_click_at', 'created_at', 'updated_at', 'is_active']

    def validate_image_url(self, value):
        """验证并转换图片URL"""
        if not value:
            return value
        
        # 如果已经是完整URL，直接返回
        if value.startswith('http://') or value.startswith('https://'):
            return value
        
        # 如果是相对路径，转换为完整URL
        if value.startswith('/'):
            request = self.context.get('request')
            if request:
                request_scheme = request.scheme
                request_host = request.get_host()
                return f"{request_scheme}://{request_host}{value}"
            else:
                # 如果没有request上下文，尝试使用默认配置
                from django.conf import settings
                # 开发环境默认使用 http://localhost:8000
                default_host = 'localhost:8000'
                return f"http://{default_host}{value}"
        
        return value

    def validate(self, attrs):
        start_time = attrs.get('start_time', getattr(self.instance, 'start_time', None))
        end_time = attrs.get('end_time', getattr(self.instance, 'end_time', None))
        if start_time and end_time and start_time >= end_time:
            raise serializers.ValidationError({'end_time': '结束时间必须大于开始时间'})
        return attrs

    def get_is_active(self, obj):
        return obj.is_active

