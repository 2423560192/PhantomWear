"""
积分序列化器
"""
from rest_framework import serializers
from .models import ScoreAudit


class ScoreAuditSerializer(serializers.ModelSerializer):
    """积分审计序列化器"""
    feature_display = serializers.CharField(source='get_feature_display', read_only=True)
    
    class Meta:
        model = ScoreAudit
        fields = ['id', 'username', 'feature', 'feature_display', 'delta', 
                  'before_score', 'after_score', 'extra', 'ts']
        read_only_fields = ['id', 'ts']


class ScoreHistoryQuerySerializer(serializers.Serializer):
    """积分历史查询序列化器"""
    username = serializers.CharField(required=False)
    feature = serializers.CharField(required=False)
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)
    page = serializers.IntegerField(default=1, min_value=1)
    page_size = serializers.IntegerField(default=20, min_value=1, max_value=100)

