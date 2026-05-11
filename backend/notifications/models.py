from django.conf import settings
from django.db import models


class Notification(models.Model):
    """通知 —— database-design.md §13"""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='接收用户',
    )
    text = models.CharField('正文', max_length=500)
    is_read = models.BooleanField('已读', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        db_table = 'notifications_notification'
        verbose_name = '通知'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['user', 'is_read'], name='idx_notifications_user_read'),
        ]
        ordering = ['-created_at']
