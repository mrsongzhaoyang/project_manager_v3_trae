from django.conf import settings
from django.db import models

from projects.models import Project


class ActivityLog(models.Model):
    """活动日志 —— database-design.md §12"""

    LT_TASK = 'task'
    LT_FILE = 'file'
    LT_PROJECT = 'project'
    LT_OTHER = 'other'
    LOG_TYPE_CHOICES = (
        (LT_TASK, '任务'),
        (LT_FILE, '文件'),
        (LT_PROJECT, '项目'),
        (LT_OTHER, '其他'),
    )

    project = models.ForeignKey(
        Project,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activity_logs',
        verbose_name='项目',
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='activity_logs',
        verbose_name='操作人',
    )
    actor_name_snapshot = models.CharField('操作人姓名快照', max_length=64, blank=True)
    action = models.CharField('操作描述', max_length=500)
    log_type = models.CharField('类型', max_length=20, choices=LOG_TYPE_CHOICES)
    occurred_at = models.DateTimeField('发生时间')
    metadata = models.TextField('扩展 JSON', blank=True)

    class Meta:
        db_table = 'audit_activity_log'
        verbose_name = '活动日志'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['project', 'occurred_at'], name='idx_audit_log_project_time'),
        ]
        ordering = ['-occurred_at']
