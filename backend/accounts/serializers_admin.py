from django.contrib.auth.models import User
from rest_framework import serializers

from accounts.models import UserProfile


class AdminUserListSerializer(serializers.ModelSerializer):
    display_name = serializers.CharField(source='profile.display_name', read_only=True)
    platform_role = serializers.CharField(source='profile.platform_role', read_only=True)

    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'is_active', 'date_joined',
            'display_name', 'platform_role',
        )
        read_only_fields = fields


class AdminUserPatchSerializer(serializers.Serializer):
    platform_role = serializers.ChoiceField(
        choices=UserProfile.PLATFORM_ROLE_CHOICES,
        required=False,
    )
    is_active = serializers.BooleanField(required=False)

    def validate(self, attrs):
        user = self.context['user_instance']
        request_user = self.context['request'].user
        new_role = attrs.get('platform_role')
        if new_role == UserProfile.PLATFORM_MEMBER and user.id == request_user.id:
            others = (
                UserProfile.objects.filter(platform_role=UserProfile.PLATFORM_SUPER_ADMIN)
                .exclude(user_id=user.id)
                .exists()
            )
            if not others:
                raise serializers.ValidationError(
                    {'platform_role': '不能取消自己唯一的超级管理员身份，请先指定其他超级管理员。'},
                )
        if 'is_active' in attrs and attrs['is_active'] is False and user.id == request_user.id:
            raise serializers.ValidationError({'is_active': '不能停用当前登录账号。'})
        return attrs

    def save(self):
        user = self.context['user_instance']
        profile = user.profile
        if 'platform_role' in self.validated_data:
            profile.platform_role = self.validated_data['platform_role']
            profile.save(update_fields=['platform_role'])
        if 'is_active' in self.validated_data:
            user.is_active = self.validated_data['is_active']
            user.save(update_fields=['is_active'])
        user.refresh_from_db()
        return user
