from django.contrib.auth.models import User
from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.access import accessible_project_ids, accessible_projects_queryset, can_access_project
from core.utils.response import ok
from projects.models import Project
from tasks.models import Task


_TASK_LABEL = {
    'todo': '待处理',
    'doing': '进行中',
    'done': '已完成',
    'closed': '已关闭',
}


class DashboardSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        scoped_pid = (request.query_params.get('project_id') or '').strip()
        scoped_project = None
        if scoped_pid:
            project = get_object_or_404(Project, pk=scoped_pid)
            if not can_access_project(user, project):
                return Response(
                    {'code': 40301, 'message': '无权查看该项目仪表盘数据', 'data': {}},
                    status=status.HTTP_403_FORBIDDEN,
                )
            proj_qs = Project.objects.filter(pk=project.id)
            task_base = Task.objects.filter(project_id=project.id)
            scoped_project = {'id': project.id, 'name': project.name}
        else:
            proj_qs = accessible_projects_queryset(user)
            pids = accessible_project_ids(user)
            task_base = Task.objects.all()
            if pids is not None:
                task_base = task_base.filter(project_id__in=pids) if pids else task_base.none()

        project_count = proj_qs.count()

        task_count = task_base.count()
        denom = task_count or 1
        completed = task_base.filter(status__in=['done', 'closed']).count()
        completion_rate = int(round(completed * 100 / denom))

        pie_raw = task_base.values('status').annotate(value=Count('id')).order_by()
        task_status_pie = [
            {
                'name': row['status'],
                'label': _TASK_LABEL.get(row['status'], row['status']),
                'value': row['value'],
            }
            for row in pie_raw
        ]

        assignee_counts = (
            task_base.filter(assignee__isnull=False)
            .values('assignee_id')
            .annotate(c=Count('id'))
            .order_by('-c')[:10]
        )
        max_c = max((x['c'] for x in assignee_counts), default=1)
        member_load = []
        for row in assignee_counts:
            uid = row['assignee_id']
            u = User.objects.filter(pk=uid).select_related('profile').first()
            name = u.username if u else str(uid)
            if u and hasattr(u, 'profile') and u.profile.display_name:
                name = u.profile.display_name
            member_load.append({
                'user_id': uid,
                'name': name,
                'percent': int(round(row['c'] * 100 / max_c)),
            })

        recent = task_base.select_related('project').order_by('-updated_at')[:10]
        recent_tasks = []
        for t in recent:
            recent_tasks.append({
                'id': t.id,
                'title': t.title,
                'status': t.status,
                'status_label': _TASK_LABEL.get(t.status, t.status),
                'project_id': t.project_id,
                'project_name': t.project.name,
            })

        return Response(
            ok({
                'scope': {
                    'mode': 'project' if scoped_project else 'all',
                    'project': scoped_project,
                },
                'stats': {
                    'project_count': project_count,
                    'task_count': task_count,
                    'completion_rate': completion_rate,
                },
                'task_status_pie': task_status_pie,
                'member_load': member_load,
                'recent_tasks': recent_tasks,
            }),
        )
