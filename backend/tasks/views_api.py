import csv
from io import StringIO

from django.db.models import Q
from django.http import HttpResponse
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

_CSV_STATUS = _COLUMN_TITLES
_CSV_PRIORITY = {'high': '高', 'medium': '中', 'low': '低'}


def _assignee_csv_label(task):
    if not task.assignee_id:
        return ''
    u = task.assignee
    p = getattr(u, 'profile', None)
    return (p.display_name if p and p.display_name else None) or u.username


def _tasks_for_user(user):
    qs = Task.objects.all()
    ids = accessible_project_ids(user)
    if ids is not None:
        qs = qs.filter(project_id__in=ids) if ids else qs.none()
    return qs.select_related('assignee', 'assignee__profile')


def _apply_board_filters(qs, request):
    """看板列表：负责人关键字 + 截止日期区间（闭区间，与 null 截止互斥）。"""
    q_assignee = (request.query_params.get('assignee_q') or '').strip()
    if q_assignee:
        qs = qs.filter(
            Q(assignee__username__icontains=q_assignee)
            | Q(assignee__profile__display_name__icontains=q_assignee),
        )
    due_from = (request.query_params.get('due_from') or '').strip()
    due_to = (request.query_params.get('due_to') or '').strip()
    if due_from:
        qs = qs.filter(due_date__gte=due_from)
    if due_to:
        qs = qs.filter(due_date__lte=due_to)
    if due_from or due_to:
        qs = qs.exclude(due_date__isnull=True)
    return qs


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
            qs = _apply_board_filters(qs, request)
            columns.append({
                'status': key,
                'title': _COLUMN_TITLES[key],
                'tasks': TaskSerializer(qs, many=True).data,
            })
        return Response(ok({'project_id': int(pid), 'columns': columns}))


class TaskExportCsvView(APIView):
    """导出当前项目任务为 CSV，筛选与看板一致（负责人关键字 + 截止日期区间）。"""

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
        qs = (
            Task.objects.filter(project_id=pid)
            .select_related('assignee', 'assignee__profile')
            .order_by('status', 'sort_order', 'id')
        )
        qs = _apply_board_filters(qs, request)
        buf = StringIO()
        w = csv.writer(buf)
        w.writerow(
            [
                'id',
                'title',
                'status',
                'priority',
                'assignee',
                'start_date',
                'due_date',
                'comments_count',
                'attachments_count',
            ],
        )
        for t in qs:
            w.writerow(
                [
                    t.id,
                    t.title,
                    _CSV_STATUS.get(t.status, t.status),
                    _CSV_PRIORITY.get(t.priority, t.priority),
                    _assignee_csv_label(t),
                    t.start_date.isoformat() if t.start_date else '',
                    t.due_date.isoformat() if t.due_date else '',
                    t.comments_count,
                    t.attachments_count,
                ],
            )
        payload = '\ufeff' + buf.getvalue()
        resp = HttpResponse(payload.encode('utf-8'), content_type='text/csv; charset=utf-8')
        resp['Content-Disposition'] = f'attachment; filename="tasks_project_{pid}.csv"'
        return resp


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
        aq = (self.request.query_params.get('assignee_q') or '').strip()
        if aq:
            qs = qs.filter(
                Q(assignee__username__icontains=aq)
                | Q(assignee__profile__display_name__icontains=aq),
            )
        due_from = (self.request.query_params.get('due_from') or '').strip()
        due_to = (self.request.query_params.get('due_to') or '').strip()
        if due_from:
            qs = qs.filter(due_date__gte=due_from)
        if due_to:
            qs = qs.filter(due_date__lte=due_to)
        if due_from or due_to:
            qs = qs.exclude(due_date__isnull=True)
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
