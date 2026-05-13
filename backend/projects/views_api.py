from django.contrib.auth.models import User
from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from auditlog.models import ActivityLog
from auditlog.services import record_activity
from core.access import (
    PROJECT_MEMBER,
    accessible_projects_queryset,
    is_platform_super_admin,
    is_project_admin,
)
from core.pagination import StandardPagination
from core.permissions import IsPlatformSuperAdmin
from core.utils.response import ok
from projects.models import Project, ProjectMember
from projects.serializers import (
    ProjectCreateSerializer,
    ProjectMemberCreateSerializer,
    ProjectMemberSerializer,
    ProjectSerializer,
)

_MEMBERS_PREFETCH = Prefetch(
    'memberships',
    queryset=ProjectMember.objects.select_related('user', 'user__profile').order_by('joined_at', 'id'),
)


class ProjectListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsPlatformSuperAdmin()]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ProjectCreateSerializer
        return ProjectSerializer

    def get_queryset(self):
        qs = accessible_projects_queryset(self.request.user).order_by('-updated_at')
        st = self.request.query_params.get('status')
        if st:
            qs = qs.filter(status=st)
        kw = self.request.query_params.get('search')
        if kw:
            qs = qs.filter(name__icontains=kw) | qs.filter(description__icontains=kw)
        return qs.distinct().prefetch_related(_MEMBERS_PREFETCH)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            ser = self.get_serializer(page, many=True)
            p = self.paginator
            return Response(
                ok({
                    'count': p.page.paginator.count,
                    'next': p.get_next_link(),
                    'previous': p.get_previous_link(),
                    'results': ser.data,
                }),
            )
        ser = self.get_serializer(queryset, many=True)
        return Response(ok({'count': queryset.count(), 'next': None, 'previous': None, 'results': ser.data}))

    def perform_create(self, serializer):
        project = serializer.save()
        record_activity(
            actor=self.request.user,
            project=project,
            log_type=ActivityLog.LT_PROJECT,
            action=f'新建项目「{project.name}」',
        )


class ProjectDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ProjectSerializer

    def get_queryset(self):
        return accessible_projects_queryset(self.request.user).prefetch_related(_MEMBERS_PREFETCH)

    def perform_update(self, serializer):
        project = self.get_object()
        if not (
            is_platform_super_admin(self.request.user)
            or is_project_admin(self.request.user, project)
        ):
            raise PermissionDenied('仅超级管理员或项目管理员可编辑项目')
        serializer.save()
        p = serializer.instance
        record_activity(
            actor=self.request.user,
            project=p,
            log_type=ActivityLog.LT_PROJECT,
            action=f'更新了项目「{p.name}」',
        )

    def perform_destroy(self, instance):
        if not is_platform_super_admin(self.request.user):
            raise PermissionDenied('仅超级管理员可删除项目')
        name = instance.name
        record_activity(
            actor=self.request.user,
            project=instance,
            log_type=ActivityLog.LT_PROJECT,
            action=f'删除项目「{name}」',
        )
        instance.delete()

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(ok({}, message='已删除'), status=status.HTTP_200_OK)


class ProjectInviteCandidatesView(APIView):
    """尚未加入本项目的用户列表，供邀请时选择（按登录名 / 显示名搜索）。"""

    permission_classes = [IsAuthenticated]

    def get(self, request, project_id):
        project = get_object_or_404(
            accessible_projects_queryset(request.user),
            pk=project_id,
        )
        if not (
            is_platform_super_admin(request.user)
            or is_project_admin(request.user, project)
        ):
            raise PermissionDenied('仅超级管理员或项目管理员可查看可邀请成员')
        member_ids = list(project.memberships.values_list('user_id', flat=True))
        qs = User.objects.filter(is_active=True).select_related('profile')
        if member_ids:
            qs = qs.exclude(pk__in=member_ids)
        qs = qs.order_by('username')
        q = (request.query_params.get('q') or '').strip()
        if q:
            qs = qs.filter(
                Q(username__icontains=q) | Q(profile__display_name__icontains=q),
            ).distinct()[:50]
        else:
            qs = qs[:30]
        rows = []
        for u in qs:
            prof = getattr(u, 'profile', None)
            dn = (prof.display_name if prof else '') or ''
            rows.append({
                'id': u.id,
                'username': u.username,
                'display_name': dn,
            })
        return Response(ok({'results': rows}))


class ProjectMemberListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, project_id):
        project = get_object_or_404(
            accessible_projects_queryset(request.user),
            pk=project_id,
        )
        qs = project.memberships.select_related('user').order_by('joined_at')
        return Response(ok(ProjectMemberSerializer(qs, many=True).data))

    def post(self, request, project_id):
        project = get_object_or_404(
            accessible_projects_queryset(request.user),
            pk=project_id,
        )
        if not (
            is_platform_super_admin(request.user)
            or is_project_admin(request.user, project)
        ):
            raise PermissionDenied('仅超级管理员或项目管理员可邀请成员')
        ser = ProjectMemberCreateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = ser.validated_data.pop('_invite_user')
        role = ser.validated_data.get('project_role') or PROJECT_MEMBER
        if not is_platform_super_admin(request.user):
            role = PROJECT_MEMBER
        pm, created = ProjectMember.objects.get_or_create(
            project=project,
            user=user,
            defaults={'project_role': role},
        )
        if not created:
            pm.project_role = role
            pm.save(update_fields=['project_role'])
        u = user
        prof = getattr(u, 'profile', None)
        label = (prof.display_name if prof and prof.display_name else '') or u.username
        verb = '加入项目' if created else '的项目角色已更新'
        record_activity(
            actor=request.user,
            project=project,
            log_type=ActivityLog.LT_PROJECT,
            action=f'成员「{label}」（{u.username}）{verb}，角色：{role}',
        )
        return Response(
            ok(ProjectMemberSerializer(pm).data),
            status=201 if created else 200,
        )


class ProjectMemberDestroyView(APIView):
    """移出项目成员（按 ProjectMember 主键）。"""

    permission_classes = [IsAuthenticated]

    def delete(self, request, project_id, member_id):
        project = get_object_or_404(
            accessible_projects_queryset(request.user),
            pk=project_id,
        )
        if not (
            is_platform_super_admin(request.user)
            or is_project_admin(request.user, project)
        ):
            raise PermissionDenied('仅超级管理员或项目管理员可移除成员')
        pm = get_object_or_404(ProjectMember, pk=member_id, project_id=project_id)
        if pm.user_id == request.user.id:
            raise PermissionDenied('不能移出自己')
        if (
            not is_platform_super_admin(request.user)
            and project.owner_id
            and pm.user_id == project.owner_id
        ):
            raise PermissionDenied('不能移出项目负责人')
        u = pm.user
        prof = getattr(u, 'profile', None)
        label = (prof.display_name if prof and prof.display_name else '') or u.username
        record_activity(
            actor=request.user,
            project=project,
            log_type=ActivityLog.LT_PROJECT,
            action=f'已将成员「{label}」（{u.username}）移出项目',
        )
        pm.delete()
        return Response(ok({}, message='已移出'), status=status.HTTP_200_OK)
