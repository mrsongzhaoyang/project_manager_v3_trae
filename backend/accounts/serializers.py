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

    def update(self, instance, validated_data):
        if 'email' in validated_data:
            instance.email = validated_data['email']
            instance.save()
        if 'display_name' in validated_data:
            profile, _ = UserProfile.objects.get_or_create(user=instance)
            profile.display_name = validated_data['display_name']
            profile.save()
        return instance


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserMeSerializer(self.user).data
        return data
