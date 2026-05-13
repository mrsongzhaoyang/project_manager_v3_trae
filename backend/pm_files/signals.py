from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver

from pm_files.models import ProjectFile
from tasks.models import Task


def _sync_task_attachments_count(task_id):
    if not task_id:
        return
    Task.objects.filter(pk=task_id).update(
        attachments_count=ProjectFile.objects.filter(task_id=task_id).count(),
    )


@receiver(pre_save, sender=ProjectFile)
def project_file_cache_prev_task(sender, instance, **kwargs):
    instance._pm_prev_task_id = None
    if not instance.pk:
        return
    row = ProjectFile.objects.filter(pk=instance.pk).only('task_id').first()
    if row:
        instance._pm_prev_task_id = row.task_id


@receiver(post_save, sender=ProjectFile)
def project_file_after_save(sender, instance, **kwargs):
    ids = set()
    if instance.task_id:
        ids.add(instance.task_id)
    prev = getattr(instance, '_pm_prev_task_id', None)
    if prev and prev != instance.task_id:
        ids.add(prev)
    for tid in ids:
        _sync_task_attachments_count(tid)


@receiver(post_delete, sender=ProjectFile)
def project_file_after_delete(sender, instance, **kwargs):
    if instance.task_id:
        _sync_task_attachments_count(instance.task_id)
