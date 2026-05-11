from django.db.models import Q
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.access import accessible_project_ids, accessible_projects_queryset
from core.utils.response import ok
from pm_files.models import ProjectFile
from tasks.models import Task


class GlobalSearchView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        q = (request.query_params.get('q') or '').strip()
        typ = request.query_params.get('type') or 'all'
        if len(q) < 1:
            return Response(ok({'projects': [], 'tasks': [], 'files': []}))

        user = request.user
        pids = accessible_project_ids(user)
        proj_qs = accessible_projects_queryset(user)

        projects = []
        tasks = []
        files = []

        if typ in ('all', 'project'):
            pq = proj_qs.filter(Q(name__icontains=q) | Q(description__icontains=q))[:20]
            for p in pq:
                projects.append({'id': p.id, 'name': p.name, 'status': p.status})

        if typ in ('all', 'task'):
            tq = Task.objects.filter(Q(title__icontains=q) | Q(description__icontains=q))
            if pids is not None:
                tq = tq.filter(project_id__in=pids) if pids else tq.none()
            for t in tq.select_related('project')[:20]:
                tasks.append({
                    'id': t.id,
                    'title': t.title,
                    'project_id': t.project_id,
                    'project_name': t.project.name,
                })

        if typ in ('all', 'file'):
            fq = ProjectFile.objects.filter(original_name__icontains=q)
            if pids is not None:
                fq = fq.filter(project_id__in=pids) if pids else fq.none()
            for f in fq[:20]:
                files.append({
                    'id': f.id,
                    'original_name': f.original_name,
                    'project_id': f.project_id,
                })

        return Response(ok({'projects': projects, 'tasks': tasks, 'files': files}))
