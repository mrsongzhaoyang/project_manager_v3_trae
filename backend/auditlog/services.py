"""写入活动日志（业务操作处调用）。"""

from django.utils import timezone

from auditlog.models import ActivityLog


def actor_display_name(user):
    if not user or not getattr(user, 'is_authenticated', False):
        return ''
    p = getattr(user, 'profile', None)
    return (p.display_name if p and p.display_name else '') or user.get_username()


def record_activity(*, actor, project, log_type, action, actor_name_snapshot=None):
    """创建一条活动日志。"""
    ActivityLog.objects.create(
        project=project,
        actor=actor if actor and getattr(actor, 'is_authenticated', False) else None,
        actor_name_snapshot=actor_name_snapshot or actor_display_name(actor),
        action=action[:500],
        log_type=log_type,
        occurred_at=timezone.now(),
    )
