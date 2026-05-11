from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    """用户扩展资料 —— database-design.md §4"""

    PLATFORM_SUPER_ADMIN = 'super_admin'
    PLATFORM_MEMBER = 'member'
    PLATFORM_ROLE_CHOICES = (
        (PLATFORM_SUPER_ADMIN, '超级管理员'),
        (PLATFORM_MEMBER, '普通用户'),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
        db_column='user_id',
        verbose_name='用户',
    )
    display_name = models.CharField('显示姓名', max_length=64, blank=True)
    platform_role = models.CharField(
        '平台角色',
        max_length=32,
        choices=PLATFORM_ROLE_CHOICES,
        default=PLATFORM_MEMBER,
        db_index=True,
    )
    role = models.CharField('业务角色', max_length=32, blank=True)
    avatar = models.CharField('头像 URL', max_length=512, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'accounts_user_profile'
        verbose_name = '用户扩展资料'
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.display_name or self.user.username
