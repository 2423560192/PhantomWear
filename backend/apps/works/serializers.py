"""
作品相关序列化器
"""
from rest_framework import serializers
from django.utils import timezone
from django.urls import reverse
from apps.users.serializers import UserSerializer
from .models import Work, WorkLike, WorkFavorite
from .utils import get_compressed_image_url


class WorkSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()
    is_owner = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    is_favorited = serializers.SerializerMethodField()
    can_download = serializers.SerializerMethodField()
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = Work
        fields = [
            'id',
            'title',
            'description',
            'cover_url',
            'file_url',
            'download_url',
            'can_download',
            'price',
            'tags',
            'category',
            'ai_type',
            'visibility',
            'status',
            'review_comment',
            'reject_reason',
            'reviewed_at',
            'is_blocked',
            'block_reason',
            'blocked_at',
            'likes_count',
            'favorites_count',
            'purchase_count',
            'view_count',
            'is_featured',
            'created_at',
            'updated_at',
            'author',
            'is_owner',
            'is_liked',
            'is_favorited',
        ]
        read_only_fields = [
            'status',
            'review_comment',
            'reject_reason',
            'reviewed_at',
            'is_blocked',
            'block_reason',
            'blocked_at',
            'likes_count',
            'favorites_count',
            'purchase_count',
            'view_count',
            'created_at',
            'updated_at',
            'author',
            'is_owner',
            'is_liked',
            'is_favorited',
            'download_url',
            'can_download',
        ]

    def get_author(self, obj):
        return UserSerializer(obj.user).data

    def get_is_owner(self, obj):
        request = self.context.get('request')
        if not request or request.user.is_anonymous:
            return False
        return obj.user == request.user

    def _get_user_flags(self, obj):
        request = self.context.get('request')
        if not request or request.user.is_anonymous:
            return None, None, False

        user = request.user
        liked = WorkLike.objects.filter(work=obj, user=user).exists()
        favorited = WorkFavorite.objects.filter(work=obj, user=user).exists()
        purchased = getattr(obj, '_is_purchased', None)
        if purchased is None:
            purchased = obj.is_free or obj.user == user
        return liked, favorited, purchased

    def get_is_liked(self, obj):
        liked, _, _ = self._get_user_flags(obj)
        return bool(liked)

    def get_is_favorited(self, obj):
        _, favorited, _ = self._get_user_flags(obj)
        return bool(favorited)

    def get_can_download(self, obj):
        _, _, purchased = self._get_user_flags(obj)
        return bool(purchased or obj.is_free)

    def get_download_url(self, obj):
        if self.get_can_download(obj):
            url = reverse('work-download', kwargs={'pk': obj.pk})
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(url)
            return url
        return ''

    def validate_price(self, value):
        if value < 0 or value > 10000:
            raise serializers.ValidationError('价格需在0-10000积分之间')
        return value

    def validate_tags(self, value):
        if isinstance(value, list):
            return [str(tag).strip() for tag in value if str(tag).strip()]
        if isinstance(value, str):
            return [tag.strip() for tag in value.split(',') if tag.strip()]
        return []

    def create(self, validated_data):
        request = self.context.get('request')
        validated_data['user'] = request.user
        return Work.objects.create(**validated_data)

    def update(self, instance, validated_data):
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.updated_at = timezone.now()
        instance.save()
        return instance

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if not data.get('can_download'):
            data['file_url'] = ''
            data['download_url'] = ''
        if data.get('tags') is None:
            data['tags'] = []
        
        # 使用压缩版本的封面图用于展示（降低画质，防止截图）
        if data.get('cover_url'):
            data['cover_url'] = get_compressed_image_url(
                data['cover_url'], 
                quality=60, 
                max_width=1920, 
                max_height=1920,
                work_id=instance.id
            )
        
        return data


class WorkLikeSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=['like', 'unlike'])


class WorkFavoriteSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=['favorite', 'unfavorite'])


class WorkSummarySerializer(serializers.ModelSerializer):
    author = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Work
        fields = [
            'id',
            'title',
            'cover_url',
            'price',
            'category',
            'ai_type',
            'status',
            'is_blocked',
            'likes_count',
            'favorites_count',
            'purchase_count',
            'created_at',
            'author',
        ]
        read_only_fields = fields
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        # 使用压缩版本的封面图用于展示（降低画质，防止截图）
        if data.get('cover_url'):
            data['cover_url'] = get_compressed_image_url(
                data['cover_url'], 
                quality=60, 
                max_width=1920, 
                max_height=1920,
                work_id=instance.id
            )
        return data


class WorkLikeRecordSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()
    liked_at = serializers.DateTimeField(source='created_at', read_only=True)

    class Meta:
        model = WorkLike
        fields = ['id', 'user', 'liked_at']
        read_only_fields = fields

    def get_user(self, obj):
        return {
            'username': obj.user.username,
            'phone': obj.user.phone,
            'email': obj.user.email,
        }


class WorkAdminSerializer(serializers.ModelSerializer):
    author = UserSerializer(source='user', read_only=True)
    reviewer = UserSerializer(read_only=True)
    blocked_by = UserSerializer(read_only=True)

    class Meta:
        model = Work
        fields = [
            'id',
            'title',
            'description',
            'cover_url',
            'price',
            'tags',
            'category',
            'ai_type',
            'visibility',
            'status',
            'review_comment',
            'reject_reason',
            'reviewed_at',
            'reviewer',
            'is_blocked',
            'block_reason',
            'blocked_at',
            'blocked_by',
            'likes_count',
            'favorites_count',
            'purchase_count',
            'view_count',
            'is_featured',
            'created_at',
            'updated_at',
            'author',
        ]
        read_only_fields = fields


class WorkApproveSerializer(serializers.Serializer):
    comment = serializers.CharField(max_length=255, allow_blank=True, required=False)


class WorkRejectSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=255)


class WorkBlockSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=['block', 'unblock'], default='block')
    reason = serializers.CharField(max_length=255, allow_blank=True, required=False)


class WorkFavoriteRecordSerializer(serializers.ModelSerializer):
    work = WorkSummarySerializer(read_only=True)
    favorited_at = serializers.DateTimeField(source='created_at', read_only=True)

    class Meta:
        model = WorkFavorite
        fields = ['id', 'work', 'favorited_at']
        read_only_fields = fields


class WorkFavoriteUserSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()
    favorited_at = serializers.DateTimeField(source='created_at', read_only=True)

    class Meta:
        model = WorkFavorite
        fields = ['id', 'user', 'favorited_at']
        read_only_fields = fields

    def get_user(self, obj):
        return {
            'username': obj.user.username,
            'phone': obj.user.phone,
            'email': obj.user.email,
        }


class WorkBatchOperationSerializer(serializers.Serializer):
    work_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        help_text='作品ID列表'
    )
    action = serializers.ChoiceField(
        choices=['delete', 'approve', 'reject', 'block', 'unblock', 'set_featured', 'unset_featured'],
        help_text='操作类型'
    )
    reason = serializers.CharField(
        max_length=255,
        allow_blank=True,
        required=False,
        help_text='操作原因（审核拒绝、屏蔽时必填）'
    )
    comment = serializers.CharField(
        max_length=255,
        allow_blank=True,
        required=False,
        help_text='审核备注（可选）'
    )


