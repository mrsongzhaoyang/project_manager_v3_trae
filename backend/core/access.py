"""项目与平台级访问控制（角色：超级管理员 / 项目管理员 / 普通成员）。"""
from django.contrib.auth.models import AnonymousUser

from projects.models import ProjectMember

PLATFORM_SUPER_ADMIN = 'super_admin'
PLATFORM_MEMBER = 'member'

PROJECT_ADMIN = 'project_admin'
PROJECT_MEMBER = 'member'


def is_platform_super_admin(user) -> bool:
    if not user or isinstance(user, AnonymousUser) or not user.is_authenticated:
        return False
    p = getattr(user, 'profile', None)
    return bool(p and getattr(p, 'platform_role', None) == PLATFORM_SUPER_ADMIN)


def can_access_project(user, project) -> bool:
    if is_platform_super_admin(user):
        return True
    if not user or not user.is_authenticated or project is None:
        return False
    return ProjectMember.objects.filter(project=project, user=user).exists()


def is_project_admin(user, project) -> bool:
    if is_platform_super_admin(user):
        return True
    if not user or not user.is_authenticated or project is None:
        return False
    m = ProjectMember.objects.filter(project=project, user=user).first()
    return bool(m and m.project_role == PROJECT_ADMIN)


def accessible_projects_queryset(user, qs=None):
    from projects.models import Project

    base = qs if qs is not None else Project.objects.all()
    if is_platform_super_admin(user):
        return base
    return base.filter(memberships__user=user).distinct()


def accessible_project_ids(user):
    if is_platform_super_admin(user):
        return None
    return list(ProjectMember.objects.filter(user=user).values_list('project_id', flat=True))


def managed_project_ids(user):
    """
    用户作为「项目管理员」（membership.project_role）所管理的项目 id 列表。
    不含平台超级管理员语义；超管可见范围由调用方单独处理。
    """
    if not user or not user.is_authenticated:
        return []
    return list(
        ProjectMember.objects.filter(
            user=user,
            project_role=PROJECT_ADMIN,
        ).values_list('project_id', flat=True),
    )
