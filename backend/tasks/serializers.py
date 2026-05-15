from django.contrib.auth.models import User
from rest_framework import serializers

from core.access import can_access_project
from projects.models import Project, ProjectMember
from tasks.models import Task, TaskComment

_TASK_STATUS_LABEL = {
    'todo': '待处理', 'doing': '进行中', 'done': '已完成', 'closed': '已关闭',
}
_PRIORITY_LABEL = {'high': '高', 'medium': '中', 'low': '低'}


class TaskSerializer(serializers.ModelSerializer):
    assignee_name = serializers.SerializerMethodField()
    assignee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source='assignee',
        allow_null=True,
        required=False,
    )
    project_id = serializers.PrimaryKeyRelatedField(
        queryset=Project.objects.all(),
        source='project',
    )

    class Meta:
        model = Task
        fields = (
            'id', 'project_id', 'title', 'description', 'status', 'priority',
            'assignee_id', 'assignee_name', 'start_date', 'due_date', 'comments_count',
            'attachments_count', 'sort_order', 'created_by_id',
            'created_at', 'updated_at',
        )
        read_only_fields = (
            'comments_count', 'attachments_count', 'created_by_id',
            'created_at', 'updated_at',
        )

    def validate_project(self, project):
        request = self.context.get('request')
        if request and not can_access_project(request.user, project):
            raise serializers.ValidationError('无权在该项目下操作')
        return project

    def _resolved_assignee_id(self, attrs):
        """Writable PrimaryKeyRelatedField 使用 source=assignee，校验后 attrs 中为 assignee。"""
        assignee = attrs.get('assignee')
        if assignee is not None:
            return assignee.pk
        if attrs.get('assignee_id') is not None:
            return attrs['assignee_id']
        return None

    def validate(self, attrs):
        is_create = self.instance is None
        project = attrs.get('project')
        if project is None and self.instance is not None:
            project = self.instance.project

        if 'due_date' in attrs and attrs['due_date'] == '':
            attrs['due_date'] = None
        if 'start_date' in attrs and attrs['start_date'] == '':
            attrs['start_date'] = None

        start_d = attrs.get('start_date', serializers.empty)
        due_d = attrs.get('due_date', serializers.empty)
        eff_start = (
            start_d if start_d is not serializers.empty
            else (self.instance.start_date if self.instance else None)
        )
        eff_due = (
            due_d if due_d is not serializers.empty
            else (self.instance.due_date if self.instance else None)
        )
        if eff_start and eff_due and eff_start > eff_due:
            raise serializers.ValidationError(
                {'start_date': '开始日期不能晚于截止日期'},
            )

        assignee_id = self._resolved_assignee_id(attrs)
        if assignee_id is None and self.instance is not None:
            assignee_id = self.instance.assignee_id

        if is_create:
            if assignee_id is None:
                raise serializers.ValidationError(
                    {'assignee_id': '请指定本项目成员作为负责人'},
                )
            if attrs.get('due_date') is None:
                raise serializers.ValidationError({'due_date': '请指定截止日期'})
            if attrs.get('start_date') is None:
                raise serializers.ValidationError({'start_date': '请指定开始日期'})

        if assignee_id is not None and project is not None:
            if not ProjectMember.objects.filter(project=project, user_id=assignee_id).exists():
                raise serializers.ValidationError(
                    {'assignee_id': '负责人必须是本项目成员'},
                )

        return attrs

    def create(self, validated_data):
        request = self.context.get('request')
        user = getattr(request, 'user', None)
        if user and user.is_authenticated:
            validated_data.setdefault('created_by', user)
        return super().create(validated_data)

    def get_assignee_name(self, obj):
        if not obj.assignee_id:
            return None
        u = obj.assignee
        p = getattr(u, 'profile', None)
        return (p.display_name if p and p.display_name else None) or u.username


class TaskCommentSerializer(serializers.ModelSerializer):
    author_name = serializers.SerializerMethodField()

    class Meta:
        model = TaskComment
        fields = ('id', 'task_id', 'author_id', 'author_name', 'content', 'created_at')
        read_only_fields = ('task_id', 'author_id', 'created_at')

    def get_author_name(self, obj):
        if not obj.author_id:
            return None
        u = obj.author
        p = getattr(u, 'profile', None)
        return (p.display_name if p and p.display_name else None) or u.username


class TaskBoardColumnSerializer(serializers.Serializer):
    """用于文档中的 columns 结构组装（非 Model）。"""
    status = serializers.CharField()
    title = serializers.CharField()
    tasks = TaskSerializer(many=True)
