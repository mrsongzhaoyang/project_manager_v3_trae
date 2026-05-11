from rest_framework import permissions

from core.access import is_platform_super_admin


class IsPlatformSuperAdmin(permissions.BasePermission):
    """仅平台超级管理员（可创建/删除项目等）。"""

    message = '仅超级管理员可执行此操作'

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and is_platform_super_admin(request.user),
        )
