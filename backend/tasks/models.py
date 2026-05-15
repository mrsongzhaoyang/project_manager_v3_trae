from django.conf import settings
from django.db import models

from projects.models import Project


class Task(models.Model):
    """任务 —— database-design.md §7"""

    ST_TODO = 'todo'
    ST_DOING = 'doing'
    ST_DONE = 'done'
    ST_CLOSED = 'closed'
    STATUS_CHOICES = (
        (ST_TODO, '待处理'),
        (ST_DOING, '进行中'),
        (ST_DONE, '已完成'),
        (ST_CLOSED, '已关闭'),
    )

    PR_HIGH = 'high'
    PR_MEDIUM = 'medium'
    PR_LOW = 'low'
    PRIORITY_CHOICES = (
        (PR_HIGH, '高'),
        (PR_MEDIUM, '中'),
        (PR_LOW, '低'),
    )

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='tasks',
        verbose_name='项目',
    )
    title = models.CharField('标题', max_length=255)
    description = models.TextField('描述', blank=True)
    status = models.CharField(
        '看板状态', max_length=20, choices=STATUS_CHOICES, default=ST_TODO,
    )
    priority = models.CharField(
        '优先级', max_length=10, choices=PRIORITY_CHOICES, default=PR_MEDIUM,
    )
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tasks',
        verbose_name='负责人',
    )
    due_date = models.DateField('截止日期', null=True, blank=True)
    start_date = models.DateField('开始日期', null=True, blank=True)
    comments_count = models.PositiveIntegerField('评论数', default=0)
    attachments_count = models.PositiveIntegerField('附件数', default=0)
    sort_order = models.IntegerField('排序', default=0)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_tasks',
        verbose_name='创建人',
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'tasks_task'
        verbose_name = '任务'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['project', 'status'], name='idx_tasks_task_project_status'),
        ]

    def __str__(self):
        return self.title


class TaskComment(models.Model):
    """任务评论 —— database-design.md §8"""

    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='任务',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='task_comments',
        verbose_name='作者',
    )
    content = models.TextField('内容')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'tasks_task_comment'
        verbose_name = '任务评论'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['task'], name='idx_tasks_task_comment_task'),
        ]
