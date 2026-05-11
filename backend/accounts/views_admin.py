"""平台超级管理员：用户与权限说明（配置入口）。"""
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import UserProfile
from accounts.serializers_admin import AdminUserListSerializer, AdminUserPatchSerializer
from core.access import PROJECT_ADMIN, PROJECT_MEMBER
from core.pagination import StandardPagination
from core.permissions import IsPlatformSuperAdmin
from core.utils.response import ok


def _permission_catalog():
    """与代码实现一致的权限说明（供管理端展示，后续可改为 DB 配置）。"""
    return {
        'version': 1,
        'platform_roles': [
            {
                'code': UserProfile.PLATFORM_SUPER_ADMIN,
                'label': '平台超级管理员',
                'capabilities': [
                    '创建 / 删除任意项目',
                    '创建项目时指定项目管理员（project_admin_user_id）',
                    '在任意项目中邀请成员、指定项目管理员（project_role）',
                    '查看全部项目及跨项目数据（仪表盘、搜索等按实现范围）',
                    '访问「平台权限与用户」配置页',
                ],
            },
            {
                'code': UserProfile.PLATFORM_MEMBER,
                'label': '平台普通用户',
                'capabilities': [
                    '注册后默认角色；不可创建 / 删除平台级项目',
                    '仅能访问已加入项目的任务、文件、日志等',
                    '在已加入项目中可创建任务（与项目管理员协作规则一致）',
                ],
            },
        ],
        'project_roles': [
            {
                'code': PROJECT_ADMIN,
                'label': '项目管理员',
                'capabilities': [
                    '编辑本项目信息',
                    '邀请普通成员加入本项目',
                    '在本项目创建与管理任务',
                ],
            },
            {
                'code': PROJECT_MEMBER,
                'label': '项目普通成员',
                'capabilities': [
                    '参与本项目协作',
                    '在本项目创建任务（若业务需收紧可单独改后端策略）',
                ],
            },
        ],
        'notes': [
            '项目内角色（project_admin / member）按项目独立；同一用户可在 A 项目为管理员、在 B 项目为成员。',
            'Django Admin（/admin/）中的 is_superuser 与业务 platform_role 不同；业务权限以 platform_role 与 ProjectMember 为准。',
        ],
    }


class AdminPermissionCatalogView(APIView):
    permission_classes = [IsAuthenticated, IsPlatformSuperAdmin]

    def get(self, request):
        return Response(ok(_permission_catalog()))


class AdminUserListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated, IsPlatformSuperAdmin]
    serializer_class = AdminUserListSerializer
    pagination_class = StandardPagination

    def get_queryset(self):
        kw = self.request.query_params.get('search')
        qs = User.objects.select_related('profile').order_by('-date_joined', '-id')
        if kw:
            qs = qs.filter(username__icontains=kw) | qs.filter(email__icontains=kw)
        return qs.distinct()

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


class AdminUserDetailPatchView(APIView):
    permission_classes = [IsAuthenticated, IsPlatformSuperAdmin]

    def get(self, request, pk):
        user = get_object_or_404(User.objects.select_related('profile'), pk=pk)
        return Response(ok(AdminUserListSerializer(user).data))

    def patch(self, request, pk):
        user = get_object_or_404(User.objects.select_related('profile'), pk=pk)
        ser = AdminUserPatchSerializer(
            data=request.data,
            partial=True,
            context={'request': request, 'user_instance': user},
        )
        ser.is_valid(raise_exception=True)
        ser.save()
        user.refresh_from_db()
        return Response(ok(AdminUserListSerializer(user).data))
