import csv
from io import StringIO

from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from auditlog.models import ActivityLog
from auditlog.serializers import ActivityLogSerializer
from core.access import (
    can_access_project,
    is_platform_super_admin,
    managed_project_ids,
)
from core.pagination import StandardPagination
from core.utils.response import ok
from projects.models import Project


def activity_logs_base_queryset(request):
    qs = ActivityLog.objects.select_related('project', 'actor').order_by('-occurred_at')
    user = request.user
    if is_platform_super_admin(user):
        return qs
    admin_pids = managed_project_ids(user)
    if admin_pids:
        return qs.filter(Q(project_id__in=admin_pids) | Q(actor_id=user.id))
    return qs.filter(actor_id=user.id)


class ActivityLogListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = activity_logs_base_queryset(request)
        pid = request.query_params.get('project_id')
        if pid:
            project = get_object_or_404(Project, pk=pid)
            if not can_access_project(request.user, project):
                return Response(
                    {'code': 40301, 'message': '无权查看该项目日志', 'data': {}},
                    status=status.HTTP_403_FORBIDDEN,
                )
            qs = qs.filter(project_id=pid)
        lt = request.query_params.get('log_type')
        if lt:
            qs = qs.filter(log_type=lt)
        kw = request.query_params.get('keyword')
        if kw:
            qs = qs.filter(
                Q(actor_name_snapshot__icontains=kw)
                | Q(action__icontains=kw)
                | Q(log_type__icontains=kw),
            )
        paginator = StandardPagination()
        page = paginator.paginate_queryset(qs, request)
        ser = ActivityLogSerializer(page, many=True)
        return Response(
            ok({
                'count': paginator.page.paginator.count,
                'next': paginator.get_next_link(),
                'previous': paginator.get_previous_link(),
                'results': ser.data,
            }),
        )


class ActivityLogExportView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        fmt = request.data.get('format', 'csv')
        qs = activity_logs_base_queryset(request)
        pid = request.data.get('project_id')
        if pid:
            project = get_object_or_404(Project, pk=pid)
            if not can_access_project(request.user, project):
                return Response(
                    {'code': 40301, 'message': '无权导出该项目日志', 'data': {}},
                    status=status.HTTP_403_FORBIDDEN,
                )
            qs = qs.filter(project_id=pid)

        if fmt != 'csv':
            return Response(ok({'detail': '当前演示仅支持 csv'}, message='已接收导出请求'))

        buf = StringIO()
        w = csv.writer(buf)
        w.writerow(['id', 'project_id', 'actor_name', 'action', 'log_type', 'occurred_at'])
        for row in qs[:5000]:
            w.writerow([
                row.id,
                row.project_id or '',
                row.actor_name_snapshot,
                row.action,
                row.log_type,
                row.occurred_at.isoformat(),
            ])
        resp = HttpResponse('\ufeff' + buf.getvalue(), content_type='text/csv; charset=utf-8')
        resp['Content-Disposition'] = 'attachment; filename="activity_logs.csv"'
        return resp
