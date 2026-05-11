from django.contrib import admin

from auditlog.models import ActivityLog


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'log_type', 'actor_name_snapshot', 'occurred_at')
