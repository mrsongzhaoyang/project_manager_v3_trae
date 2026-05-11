from rest_framework import serializers

from auditlog.models import ActivityLog


class ActivityLogSerializer(serializers.ModelSerializer):
    actor_name = serializers.CharField(source='actor_name_snapshot', read_only=True)

    class Meta:
        model = ActivityLog
        fields = (
            'id', 'project_id', 'actor_id', 'actor_name', 'action',
            'log_type', 'occurred_at',
        )
