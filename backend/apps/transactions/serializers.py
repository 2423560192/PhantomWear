"""
交易相关序列化器
"""
from rest_framework import serializers
from apps.works.models import Work
from .models import WorkPurchase
from apps.works.serializers import WorkSerializer


class PurchaseRequestSerializer(serializers.Serializer):
    work_id = serializers.IntegerField()

    def validate_work_id(self, value):
        try:
            work = Work.objects.get(pk=value)
        except Work.DoesNotExist as exc:
            raise serializers.ValidationError('作品不存在') from exc

        request = self.context['request']
        if work.user == request.user:
            raise serializers.ValidationError('不能购买自己的作品')
        if work.status != Work.STATUS_APPROVED:
            raise serializers.ValidationError('作品未上架')
        if work.visibility != Work.VISIBILITY_PUBLIC:
            raise serializers.ValidationError('作品未公开')

        self.context['work'] = work
        return value


class WorkPurchaseSerializer(serializers.ModelSerializer):
    work = WorkSerializer(read_only=True)

    class Meta:
        model = WorkPurchase
        fields = [
            'order_no',
            'work',
            'price',
            'creator_share',
            'platform_share',
            'status',
            'created_at',
        ]


