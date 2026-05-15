from django.contrib.auth.models import User
from rest_framework import serializers

from accounts.models import UserProfile
from core.access import PROJECT_ADMIN, PROJECT_MEMBER, is_platform_super_admin
from projects.models import Project, ProjectMember


_STATUS_LABEL = {'planning': '规划中', 'active': '进行中', 'archived': '已归档'}


def member_display_names(project):
    """按加入顺序返回成员展示名（display_name 优先，否则 username）。"""
    names = []
    cache = getattr(project, '_prefetched_objects_cache', None)
    if cache and 'memberships' in cache:
        iterable = sorted(cache['memberships'], key=lambda m: (m.joined_at, m.pk))
    else:
        iterable = project.memberships.select_related('user', 'user__profile').order_by(
            'joined_at', 'id',
        )
    for m in iterable:
        u = m.user
        prof = getattr(u, 'profile', None)
        label = (prof.display_name if prof and prof.display_name else '') or u.username
        names.append(label)
    return names


def my_project_role_for_request(project, request):
    """当前用户对该项目：`super_admin` | `project_admin` | `member` | None。"""
    if not request:
        return None
    user = getattr(request, 'user', None)
    if not user or not user.is_authenticated:
        return None
    if is_platform_super_admin(user):
        return 'super_admin'
    uid = user.id
    cache = getattr(project, '_prefetched_objects_cache', None)
    if cache and 'memberships' in cache:
        for m in cache['memberships']:
            if m.user_id == uid:
                return m.project_role or PROJECT_MEMBER
        return None
    m = ProjectMember.objects.filter(project=project, user=user).first()
    if not m:
        return None
    return m.project_role or PROJECT_MEMBER


class ProjectSerializer(serializers.ModelSerializer):
    status_label = serializers.SerializerMethodField()
    member_names = serializers.SerializerMethodField()
    my_project_role = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = (
            'id', 'name', 'description', 'status', 'status_label',
            'member_count', 'member_names', 'my_project_role', 'owner_id', 'created_at', 'updated_at',
        )
        read_only_fields = ('member_count', 'member_names', 'my_project_role', 'created_at', 'updated_at')

    def get_status_label(self, obj):
        return _STATUS_LABEL.get(obj.status, obj.status)

    def get_member_names(self, obj):
        return member_display_names(obj)

    def get_my_project_role(self, obj):
        return my_project_role_for_request(obj, self.context.get('request'))


class ProjectMemberSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    display_name = serializers.SerializerMethodField()

    class Meta:
        model = ProjectMember
        fields = ('id', 'user_id', 'username', 'display_name', 'joined_at', 'project_role')
        read_only_fields = ('joined_at',)

    def get_display_name(self, obj):
        p = getattr(obj.user, 'profile', None)
        return (p.display_name if p else '') or obj.user.username


class ProjectMemberCreateSerializer(serializers.Serializer):
    """
    邀请成员：`username` 为登录名（忽略大小写）；若登录名未命中，则按「显示姓名」全局唯一匹配。
    兼容旧客户端：`user_id`。
    """

    username = serializers.CharField(required=False, allow_blank=True, max_length=150)
    user_id = serializers.IntegerField(required=False)
    project_role = serializers.CharField(required=False, allow_blank=True, max_length=32)

    def validate_project_role(self, value):
        v = (value or '').strip() or PROJECT_MEMBER
        if v not in (PROJECT_MEMBER, PROJECT_ADMIN):
            raise serializers.ValidationError('无效的项目角色')
        return v

    def validate(self, attrs):
        un = (attrs.get('username') or '').strip()
        uid = attrs.get('user_id')
        user = None
        if un:
            user = User.objects.filter(username__iexact=un).first()
            if not user:
                profiles = list(
                    UserProfile.objects.filter(display_name__iexact=un).select_related('user'),
                )
                if len(profiles) == 1:
                    user = profiles[0].user
                elif len(profiles) > 1:
                    raise serializers.ValidationError(
                        {'username': '存在多个相同显示名的用户，请改用登录用户名。'},
                    )
                else:
                    raise serializers.ValidationError(
                        {'username': '未找到该用户：请填写登录用户名，或系统中唯一的显示姓名。'},
                    )
        elif uid is not None:
            user = User.objects.filter(pk=uid).first()
            if not user:
                raise serializers.ValidationError({'user_id': '用户不存在'})
        else:
            raise serializers.ValidationError(
                {'username': '请填写要邀请的用户名（登录名或唯一显示姓名）。'},
            )
        attrs['_invite_user'] = user
        return attrs


class ProjectCreateSerializer(serializers.ModelSerializer):
    """仅超级管理员创建项目；须指定项目管理员（登录用户名或唯一显示姓名）。"""

    project_admin_username = serializers.CharField(write_only=True, required=False, allow_blank=True)
    project_admin_user_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    member_names = serializers.SerializerMethodField()
    my_project_role = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = (
            'id', 'name', 'description', 'status', 'member_count', 'member_names',
            'my_project_role', 'owner_id', 'created_at', 'updated_at',
            'project_admin_username', 'project_admin_user_id',
        )
        read_only_fields = (
            'id', 'member_count', 'member_names', 'my_project_role',
            'owner_id', 'created_at', 'updated_at',
        )

    def get_member_names(self, obj):
        return member_display_names(obj)

    def get_my_project_role(self, obj):
        return my_project_role_for_request(obj, self.context.get('request'))

    def validate(self, attrs):
        un = (attrs.get('project_admin_username') or '').strip()
        uid = attrs.get('project_admin_user_id')
        if un and uid is not None:
            raise serializers.ValidationError(
                '请只填写「项目管理员」或「用户 ID」其中一种方式。',
            )
        if not un and uid is None:
            raise serializers.ValidationError(
                {'project_admin_username': '请填写项目管理员（登录用户名或系统中唯一的显示姓名）。'},
            )
        user = None
        if un:
            user = User.objects.filter(username__iexact=un).first()
            if not user:
                profiles = list(
                    UserProfile.objects.filter(display_name__iexact=un).select_related('user'),
                )
                if len(profiles) == 1:
                    user = profiles[0].user
                elif len(profiles) > 1:
                    raise serializers.ValidationError(
                        {'project_admin_username': '存在多个相同显示名的用户，请改用登录用户名。'},
                    )
                else:
                    raise serializers.ValidationError(
                        {'project_admin_username': '未找到该用户：请填写登录用户名，或系统中唯一的显示姓名。'},
                    )
        else:
            user = User.objects.filter(pk=uid).first()
            if not user:
                raise serializers.ValidationError({'project_admin_user_id': '用户不存在'})
        attrs.pop('project_admin_username', None)
        attrs.pop('project_admin_user_id', None)
        attrs['_admin_user'] = user
        return attrs

    def create(self, validated_data):
        admin_user = validated_data.pop('_admin_user')
        validated_data['owner'] = admin_user
        project = Project.objects.create(
            name=validated_data['name'],
            description=validated_data.get('description') or '',
            status=validated_data.get('status') or Project.STATUS_PLANNING,
            owner=admin_user,
        )
        ProjectMember.objects.get_or_create(
            project=project,
            user=admin_user,
            defaults={'project_role': PROJECT_ADMIN},
        )
        pm = ProjectMember.objects.filter(project=project, user=admin_user).first()
        if pm and pm.project_role != PROJECT_ADMIN:
            pm.project_role = PROJECT_ADMIN
            pm.save(update_fields=['project_role'])
        return project
