from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from auditlog.models import ActivityLog
from auditlog.services import record_activity
from core.access import accessible_project_ids, can_access_project
from core.pagination import StandardPagination
from core.utils.response import ok
from projects.models import Project
from tasks.models import Task, TaskComment
from tasks.serializers import TaskCommentSerializer, TaskSerializer

_COLUMN_TITLES = {
    'todo': '待处理',
    'doing': '进行中',
    'done': '已完成',
    'closed': '已关闭',
}


def _tasks_for_user(user):
    qs = Task.objects.all()
    ids = accessible_project_ids(user)
    if ids is not None:
        qs = qs.filter(project_id__in=ids) if ids else qs.none()
    return qs.select_related('assignee', 'assignee__profile')


class TaskBoardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        pid = request.query_params.get('project_id')
        if not pid:
            return Response(
                {'code': 40001, 'message': '缺少 project_id', 'data': {}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        project = get_object_or_404(Project, pk=pid)
        if not can_access_project(request.user, project):
            return Response(
                {'code': 40301, 'message': '无权访问该项目', 'data': {}},
                status=status.HTTP_403_FORBIDDEN,
            )
        columns = []
        for key in ('todo', 'doing', 'done', 'closed'):
            qs = Task.objects.filter(project_id=pid, status=key).select_related(
                'assignee', 'assignee__profile',
            ).order_by('sort_order', 'id')
            columns.append({
                'status': key,
                'title': _COLUMN_TITLES[key],
                'tasks': TaskSerializer(qs, many=True).data,
            })
        return Response(ok({'project_id': int(pid), 'columns': columns}))


class TaskListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = TaskSerializer
    pagination_class = StandardPagination

    def get_queryset(self):
        qs = _tasks_for_user(self.request.user).order_by('-updated_at')
        pid = self.request.query_params.get('project_id')
        if pid:
            qs = qs.filter(project_id=pid)
        st = self.request.query_params.get('status')
        if st:
            qs = qs.filter(status=st)
        aid = self.request.query_params.get('assignee_id')
        if aid:
            qs = qs.filter(assignee_id=aid)
        return qs

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            ser = self.get_serializer(page, many=True)
            p = self.paginator
            return Response(
                ok({
                    'count': p.page.paginator.count,
                    'next': p.get_next_link(),
                    'previous': p.get_previous_link(),
                    'results': ser.data,
                }),
            )
        ser = self.get_serializer(queryset, many=True)
        return Response(ok({'count': queryset.count(), 'next': None, 'previous': None, 'results': ser.data}))

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['request'] = self.request
        return ctx

    def perform_create(self, serializer):
        task = serializer.save()
        record_activity(
            actor=self.request.user,
            project=task.project,
            log_type=ActivityLog.LT_TASK,
            action=f'创建了任务「{task.title}」',
        )


class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = TaskSerializer

    def get_queryset(self):
        return _tasks_for_user(self.request.user)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(ok({}, message='已删除'), status=status.HTTP_200_OK)

    def perform_update(self, serializer):
        task = serializer.save()
        record_activity(
            actor=self.request.user,
            project=task.project,
            log_type=ActivityLog.LT_TASK,
            action=f'更新了任务「{task.title}」',
        )

    def perform_destroy(self, instance):
        record_activity(
            actor=self.request.user,
            project=instance.project,
            log_type=ActivityLog.LT_TASK,
            action=f'删除了任务「{instance.title}」',
        )
        super().perform_destroy(instance)

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['request'] = self.request
        return ctx


class TaskCommentListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = TaskCommentSerializer
    pagination_class = StandardPagination

    def get_queryset(self):
        tid = self.kwargs['task_id']
        task = get_object_or_404(_tasks_for_user(self.request.user), pk=tid)
        return TaskComment.objects.filter(task_id=task.id).select_related(
            'author', 'author__profile',
        ).order_by('created_at')

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            ser = self.get_serializer(page, many=True)
            p = self.paginator
            return Response(
                ok({
                    'count': p.page.paginator.count,
                    'next': p.get_next_link(),
                    'previous': p.get_previous_link(),
                    'results': ser.data,
                }),
            )
        ser = self.get_serializer(queryset, many=True)
        return Response(ok({'count': queryset.count(), 'next': None, 'previous': None, 'results': ser.data}))

    def perform_create(self, serializer):
        task = get_object_or_404(_tasks_for_user(self.request.user), pk=self.kwargs['task_id'])
        serializer.save(task=task, author=self.request.user)
