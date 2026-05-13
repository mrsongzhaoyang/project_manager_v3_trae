from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from accounts.models import UserProfile


class UserMeSerializer(serializers.ModelSerializer):
    display_name = serializers.CharField(source='profile.display_name', allow_blank=True, required=False)
    platform_role = serializers.CharField(source='profile.platform_role', read_only=True)
    role = serializers.CharField(source='profile.role', allow_blank=True, required=False)
    avatar = serializers.CharField(source='profile.avatar', allow_blank=True, required=False)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'display_name', 'platform_role', 'role', 'avatar')
        read_only_fields = ('id', 'username', 'platform_role')


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=1)
    email = serializers.EmailField(required=False, allow_blank=True)
    display_name = serializers.CharField(required=False, allow_blank=True, max_length=64)

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('用户名已存在')
        return value

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            email=validated_data.get('email') or '',
        )
        dn = validated_data.get('display_name') or ''
        profile = user.profile
        profile.display_name = dn
        profile.platform_role = UserProfile.PLATFORM_MEMBER
        profile.save()
        return user


class UserMeUpdateSerializer(serializers.Serializer):
    display_name = serializers.CharField(required=False, allow_blank=True, max_length=64)
    email = serializers.EmailField(required=False, allow_blank=True)
    avatar = serializers.CharField(required=False, allow_blank=True, max_length=512)

    def update(self, instance, validated_data):
        if 'email' in validated_data:
            instance.email = validated_data['email']
            instance.save()
        if 'display_name' in validated_data or 'avatar' in validated_data:
            profile, _ = UserProfile.objects.get_or_create(user=instance)
            if 'display_name' in validated_data:
                profile.display_name = validated_data['display_name']
            if 'avatar' in validated_data:
                profile.avatar = validated_data['avatar'] or ''
            profile.save()
        return instance


class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=1)

    def validate(self, attrs):
        user = self.context['request'].user
        if not user.check_password(attrs['old_password']):
            raise serializers.ValidationError({'old_password': '原密码不正确'})
        return attrs

    def save(self):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save(update_fields=['password'])
        return user


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserMeSerializer(self.user).data
        return data
