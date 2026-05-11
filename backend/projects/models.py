from django.conf import settings
from django.db import models


class Project(models.Model):
    """项目 —— database-design.md §5"""

    STATUS_PLANNING = 'planning'
    STATUS_ACTIVE = 'active'
    STATUS_ARCHIVED = 'archived'
    STATUS_CHOICES = (
        (STATUS_PLANNING, '规划中'),
        (STATUS_ACTIVE, '进行中'),
        (STATUS_ARCHIVED, '已归档'),
    )

    name = models.CharField('项目名称', max_length=200)
    description = models.TextField('描述', blank=True)
    status = models.CharField(
        '状态', max_length=20, choices=STATUS_CHOICES, default=STATUS_PLANNING,
    )
    member_count = models.PositiveIntegerField('成员数量', default=0)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='owned_projects',
        verbose_name='负责人',
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'projects_project'
        verbose_name = '项目'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['status'], name='idx_projects_project_status'),
            models.Index(fields=['updated_at'], name='idx_projects_project_updated'),
        ]

    def __str__(self):
        return self.name


class ProjectMember(models.Model):
    """项目成员 —— database-design.md §6"""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='memberships',
        verbose_name='项目',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='project_memberships',
        verbose_name='用户',
    )
    joined_at = models.DateTimeField('加入时间', auto_now_add=True)
    project_role = models.CharField('项目内角色', max_length=32, blank=True)

    class Meta:
        db_table = 'projects_project_member'
        verbose_name = '项目成员'
        verbose_name_plural = verbose_name
        constraints = [
            models.UniqueConstraint(
                fields=['project', 'user'],
                name='uniq_project_member_project_user',
            ),
        ]
