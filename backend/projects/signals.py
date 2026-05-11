from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from projects.models import ProjectMember


def _sync_member_count(project):
    if project is None:
        return
    n = project.memberships.count()
    project.__class__.objects.filter(pk=project.pk).update(member_count=n)


@receiver(post_save, sender=ProjectMember)
def on_member_save(sender, instance, **kwargs):
    _sync_member_count(instance.project)


@receiver(post_delete, sender=ProjectMember)
def on_member_delete(sender, instance, **kwargs):
    _sync_member_count(instance.project)
