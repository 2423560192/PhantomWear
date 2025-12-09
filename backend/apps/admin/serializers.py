"""
管理员序列化器
"""
from rest_framework import serializers
from django.utils import timezone
from apps.users.models import User
from apps.works.models import Work
from apps.ads.models import Ad
from apps.scores.models import ScoreAudit
from apps.transactions.models import WorkPurchase
from apps.payments.models import RechargePackage
from apps.chat.models import ChatRoom, ChatMessage, ChatMute, ChatForbiddenWord


class AdminUserSerializer(serializers.ModelSerializer):
    """管理员用户序列化器"""
    
    class Meta:
        model = User
        fields = [
            'username',
            'phone',
            'email',
            'count',
            'is_active',
            'is_staff',
            'is_superuser',
            'created_at',
            'updated_at',
            'last_login',
        ]
        read_only_fields = ['created_at', 'updated_at', 'last_login']


class AdminUserDetailSerializer(AdminUserSerializer):
    """管理员用户详情序列化器"""
    
    works_count = serializers.SerializerMethodField()
    total_earnings = serializers.SerializerMethodField()
    
    class Meta(AdminUserSerializer.Meta):
        fields = AdminUserSerializer.Meta.fields + ['works_count', 'total_earnings']
    
    def get_works_count(self, obj):
        """获取用户作品数量"""
        return obj.works.count()
    
    def get_total_earnings(self, obj):
        """获取用户总收益（从购买记录中计算）"""
        purchases = WorkPurchase.objects.filter(creator=obj, status=WorkPurchase.STATUS_COMPLETED)
        return sum(p.creator_share for p in purchases)


class AdminUserUpdateSerializer(serializers.ModelSerializer):
    """管理员更新用户序列化器"""
    
    class Meta:
        model = User
        fields = [
            'is_active',
            'is_staff',
            'is_superuser',
            'count',
        ]


class AdminWorkSerializer(serializers.ModelSerializer):
    """管理员作品序列化器"""
    
    author_username = serializers.CharField(source='user.username', read_only=True)
    author_email = serializers.EmailField(source='user.email', read_only=True)
    reviewer_username = serializers.CharField(source='reviewer.username', read_only=True, allow_null=True)
    blocker_username = serializers.CharField(source='blocked_by.username', read_only=True, allow_null=True)
    
    class Meta:
        model = Work
        fields = [
            'id',
            'title',
            'description',
            'cover_url',
            'file_url',
            'category',
            'ai_type',
            'tags',
            'price',
            'visibility',
            'status',
            'is_featured',
            'is_blocked',
            'review_comment',
            'reject_reason',
            'block_reason',
            'reviewed_at',
            'blocked_at',
            'likes_count',
            'favorites_count',
            'purchase_count',
            'view_count',
            'created_at',
            'updated_at',
            'author_username',
            'author_email',
            'reviewer_username',
            'blocker_username',
        ]
        read_only_fields = [
            'id',
            'created_at',
            'updated_at',
            'likes_count',
            'favorites_count',
            'purchase_count',
            'view_count',
            'author_username',
            'author_email',
            'reviewer_username',
            'blocker_username',
        ]


class AdminWorkReviewSerializer(serializers.Serializer):
    """作品审核序列化器"""
    
    status = serializers.ChoiceField(
        choices=['approved', 'rejected'],
        required=True,
        help_text='审核状态：approved=通过，rejected=拒绝'
    )
    review_comment = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True,
        help_text='审核意见'
    )
    reject_reason = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True,
        help_text='拒绝原因（当status=rejected时必填）'
    )
    
    def validate(self, attrs):
        if attrs['status'] == 'rejected' and not attrs.get('reject_reason'):
            raise serializers.ValidationError({
                'reject_reason': '拒绝时必须填写拒绝原因'
            })
        return attrs


class AdminWorkBlockSerializer(serializers.Serializer):
    """作品屏蔽序列化器"""
    
    is_blocked = serializers.BooleanField(required=True)
    block_reason = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True,
        help_text='屏蔽原因'
    )
    
    def validate(self, attrs):
        if attrs['is_blocked'] and not attrs.get('block_reason'):
            raise serializers.ValidationError({
                'block_reason': '屏蔽时必须填写屏蔽原因'
            })
        return attrs


class AdminAdSerializer(serializers.ModelSerializer):
    """管理员广告序列化器"""
    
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
    
    def get_is_active(self, obj):
        return obj.is_active
    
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
        start_time = attrs.get('start_time', getattr(self.instance, 'start_time', None) if self.instance else None)
        end_time = attrs.get('end_time', getattr(self.instance, 'end_time', None) if self.instance else None)
        if start_time and end_time and start_time >= end_time:
            raise serializers.ValidationError({'end_time': '结束时间必须大于开始时间'})
        return attrs


class AdminScoreAuditSerializer(serializers.ModelSerializer):
    """积分审计序列化器"""
    
    class Meta:
        model = ScoreAudit
        fields = [
            'id',
            'username',
            'feature',
            'delta',
            'before_score',
            'after_score',
            'extra',
            'ts',
        ]
        read_only_fields = fields


class AdminWorkPurchaseSerializer(serializers.ModelSerializer):
    """作品购买记录序列化器"""
    
    work_title = serializers.CharField(source='work.title', read_only=True)
    buyer_username = serializers.CharField(source='buyer.username', read_only=True)
    creator_username = serializers.CharField(source='creator.username', read_only=True)
    
    class Meta:
        model = WorkPurchase
        fields = [
            'id',
            'order_no',
            'work',
            'work_title',
            'buyer',
            'buyer_username',
            'creator',
            'creator_username',
            'price',
            'creator_share',
            'platform_share',
            'status',
            'created_at',
        ]
        read_only_fields = fields


class AdminRechargePackageSerializer(serializers.ModelSerializer):
    """充值套餐序列化器"""
    
    class Meta:
        model = RechargePackage
        fields = [
            'package_id',
            'name',
            'price',
            'score',
            'is_active',
            'sort_order',
            'description',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def validate_price(self, value):
        """验证价格必须大于0"""
        if value <= 0:
            raise serializers.ValidationError('价格必须大于0')
        return value
    
    def validate_score(self, value):
        """验证积分必须大于0"""
        if value <= 0:
            raise serializers.ValidationError('积分数量必须大于0')
        return value


class AdminStatsSerializer(serializers.Serializer):
    """管理员统计数据序列化器"""
    
    total_users = serializers.IntegerField()
    active_users = serializers.IntegerField()
    admin_users = serializers.IntegerField()
    total_works = serializers.IntegerField()
    pending_works = serializers.IntegerField()
    approved_works = serializers.IntegerField()
    blocked_works = serializers.IntegerField()
    total_ads = serializers.IntegerField()
    active_ads = serializers.IntegerField()
    total_transactions = serializers.IntegerField()
    total_revenue = serializers.IntegerField()


class AdminChatRoomSerializer(serializers.ModelSerializer):
    """管理员聊天室序列化器"""
    
    message_count = serializers.SerializerMethodField()
    muted_users_count = serializers.SerializerMethodField()
    
    class Meta:
        model = ChatRoom
        fields = [
            'id',
            'name',
            'description',
            'is_active',
            'created_by',
            'created_at',
            'updated_at',
            'message_count',
            'muted_users_count',
        ]
        read_only_fields = ['created_at', 'updated_at', 'message_count', 'muted_users_count']
    
    def get_message_count(self, obj):
        """获取消息数量"""
        return obj.messages.count()
    
    def get_muted_users_count(self, obj):
        """获取禁言用户数量"""
        return obj.muted_users.filter(is_active=True).count()


class AdminChatMessageSerializer(serializers.ModelSerializer):
    """管理员聊天消息序列化器"""
    
    user_username = serializers.CharField(source='user.username', read_only=True)
    room_name = serializers.CharField(source='room.name', read_only=True)
    
    class Meta:
        model = ChatMessage
        fields = [
            'id',
            'room',
            'room_name',
            'user',
            'user_username',
            'content',
            'message_type',
            'metadata',
            'created_at',
        ]
        read_only_fields = fields


class AdminChatMuteSerializer(serializers.ModelSerializer):
    """管理员禁言记录序列化器"""
    
    user_username = serializers.CharField(source='user.username', read_only=True)
    room_name = serializers.CharField(source='room.name', read_only=True, allow_null=True)
    muted_by_username = serializers.CharField(source='muted_by.username', read_only=True, allow_null=True)
    is_expired = serializers.SerializerMethodField()
    
    class Meta:
        model = ChatMute
        fields = [
            'id',
            'user',
            'user_username',
            'room',
            'room_name',
            'muted_by',
            'muted_by_username',
            'reason',
            'mute_type',
            'expires_at',
            'is_active',
            'created_at',
            'updated_at',
            'is_expired',
        ]
        read_only_fields = ['created_at', 'updated_at', 'is_expired', 'user_username', 'room_name', 'muted_by_username']
    
    def get_is_expired(self, obj):
        """检查是否已过期"""
        return obj.is_expired()


class AdminChatMuteCreateSerializer(serializers.Serializer):
    """创建禁言记录序列化器"""
    
    user = serializers.CharField(required=False, help_text='用户名（与user_id二选一）')
    user_id = serializers.IntegerField(required=False, help_text='用户ID（与user二选一）')
    room = serializers.IntegerField(required=False, allow_null=True, help_text='聊天室ID（为空则为全局禁言）')
    room_id = serializers.IntegerField(required=False, allow_null=True, help_text='聊天室ID（与room相同，用于兼容）')
    reason = serializers.CharField(max_length=255, required=False, allow_blank=True, help_text='禁言原因')
    mute_type = serializers.ChoiceField(choices=['room', 'global'], default='room', help_text='禁言类型')
    expires_at = serializers.DateTimeField(required=False, allow_null=True, help_text='解禁时间（为空则为永久禁言）')
    duration_hours = serializers.IntegerField(required=False, allow_null=True, help_text='禁言时长（小时），如果提供则自动计算expires_at')
    
    def validate(self, attrs):
        """验证用户字段"""
        user = attrs.get('user')
        user_id = attrs.get('user_id')
        
        if not user and not user_id:
            raise serializers.ValidationError('必须提供user或user_id')
        
        if user_id:
            try:
                user_obj = User.objects.get(id=user_id)
                attrs['user'] = user_obj
            except User.DoesNotExist:
                raise serializers.ValidationError('用户不存在')
        elif user:
            try:
                user_obj = User.objects.get(username=user)
                attrs['user'] = user_obj
            except User.DoesNotExist:
                raise serializers.ValidationError('用户不存在')
        
        # 处理room_id和room的兼容
        room_id = attrs.get('room_id')
        room = attrs.get('room')
        if room_id and not room:
            attrs['room'] = room_id
        
        # 处理duration_hours
        duration_hours = attrs.get('duration_hours')
        if duration_hours and not attrs.get('expires_at'):
            from django.utils import timezone
            from datetime import timedelta
            attrs['expires_at'] = timezone.now() + timedelta(hours=duration_hours)
        
        return attrs
    
    def validate_room(self, value):
        """验证聊天室是否存在"""
        if value is None:
            return None
        try:
            room = ChatRoom.objects.get(id=value, is_active=True)
            return room
        except ChatRoom.DoesNotExist:
            raise serializers.ValidationError('聊天室不存在')


class AdminChatForbiddenWordSerializer(serializers.ModelSerializer):
    """管理员违禁词序列化器"""

    created_by_username = serializers.CharField(
        source='created_by.username', read_only=True, allow_null=True
    )

    class Meta:
        model = ChatForbiddenWord
        fields = [
            'id',
            'word',
            'is_active',
            'created_by',
            'created_by_username',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['created_by', 'created_by_username', 'created_at', 'updated_at']

    def validate_word(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError('违禁词不能为空')
        return value.strip()

