from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from tasks.models import Task, TaskComment


def _sync_comment_count(task_id):
    Task.objects.filter(pk=task_id).update(comments_count=TaskComment.objects.filter(task_id=task_id).count())


@receiver(post_save, sender=TaskComment)
def on_comment_save(sender, instance, **kwargs):
    _sync_comment_count(instance.task_id)


@receiver(post_delete, sender=TaskComment)
def on_comment_delete(sender, instance, **kwargs):
    _sync_comment_count(instance.task_id)
