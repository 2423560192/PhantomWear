from rest_framework import serializers

from .models import SystemNotice


class SystemNoticeSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemNotice
        fields = [
            'id',
            'title',
            'content',
            'level',
            'is_pinned',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class SystemNoticeAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemNotice
        fields = [
            'id',
            'title',
            'content',
            'level',
            'is_pinned',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


