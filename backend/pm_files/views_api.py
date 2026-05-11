import os
import uuid

from django.conf import settings
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from auditlog.models import ActivityLog
from auditlog.services import record_activity
from core.access import accessible_projects_queryset, can_access_project
from core.pagination import StandardPagination
from core.utils.response import ok
from pm_files.models import FileCategory, ProjectFile
from pm_files.serializers import FileCategorySerializer, ProjectFileSerializer


class FileCategoryListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = FileCategory.objects.all()
        return Response(ok(FileCategorySerializer(qs, many=True).data))


class ProjectFileListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, project_id):
        get_object_or_404(accessible_projects_queryset(request.user), pk=project_id)
        qs = ProjectFile.objects.filter(project_id=project_id).select_related(
            'category', 'uploaded_by', 'uploaded_by__profile',
        ).order_by('-uploaded_at')
        cat = request.query_params.get('category_id')
        if cat:
            qs = qs.filter(category_id=cat)
        kw = request.query_params.get('search')
        if kw:
            qs = qs.filter(original_name__icontains=kw)
        paginator = StandardPagination()
        page = paginator.paginate_queryset(qs, request)
        ser = ProjectFileSerializer(page, many=True)
        return Response(
            ok({
                'count': paginator.page.paginator.count,
                'next': paginator.get_next_link(),
                'previous': paginator.get_previous_link(),
                'results': ser.data,
            }),
        )


class ProjectFileUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, project_id):
        project = get_object_or_404(accessible_projects_queryset(request.user), pk=project_id)
        f = request.FILES.get('file')
        if not f:
            return Response(
                {'code': 40001, 'message': '缺少 file', 'data': {}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        cat_id = request.POST.get('category_id')
        task_id = request.POST.get('task_id')

        upload_dir = os.path.join(settings.MEDIA_ROOT, 'uploads', str(project_id))
        os.makedirs(upload_dir, exist_ok=True)
        base = os.path.basename(f.name)
        safe_name = f'{uuid.uuid4().hex}_{base}'
        path_on_disk = os.path.join(upload_dir, safe_name)
        with open(path_on_disk, 'wb+') as dest:
            for chunk in f.chunks():
                dest.write(chunk)

        rel_path = os.path.join('uploads', str(project_id), safe_name).replace('\\', '/')
        pf = ProjectFile.objects.create(
            project=project,
            category_id=cat_id or None,
            task_id=task_id or None,
            original_name=f.name,
            storage_path=rel_path,
            size_bytes=f.size or os.path.getsize(path_on_disk),
            mime_type=getattr(f, 'content_type', '') or '',
            uploaded_by=request.user,
        )
        record_activity(
            actor=request.user,
            project=project,
            log_type=ActivityLog.LT_FILE,
            action=f'上传了文件「{pf.original_name}」',
        )
        return Response(ok(ProjectFileSerializer(pf).data), status=201)


class ProjectFileDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        pf = get_object_or_404(ProjectFile, pk=pk)
        if not can_access_project(request.user, pf.project):
            return Response(
                {'code': 40301, 'message': '无权访问该项目文件', 'data': {}},
                status=status.HTTP_403_FORBIDDEN,
            )
        project = pf.project
        orig = pf.original_name
        abs_path = os.path.join(settings.MEDIA_ROOT, pf.storage_path)
        if os.path.isfile(abs_path):
            try:
                os.remove(abs_path)
            except OSError:
                pass
        pf.delete()
        record_activity(
            actor=request.user,
            project=project,
            log_type=ActivityLog.LT_FILE,
            action=f'删除了文件「{orig}」',
        )
        return Response(ok({}, message='已删除'))


class ProjectFileDownloadView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        pf = get_object_or_404(ProjectFile, pk=pk)
        if not can_access_project(request.user, pf.project):
            return Response(
                {'code': 40301, 'message': '无权访问该项目文件', 'data': {}},
                status=status.HTTP_403_FORBIDDEN,
            )
        abs_path = os.path.join(settings.MEDIA_ROOT, pf.storage_path)
        if not os.path.isfile(abs_path):
            return Response(
                {'code': 40401, 'message': '文件不存在', 'data': {}},
                status=status.HTTP_404_NOT_FOUND,
            )
        return FileResponse(
            open(abs_path, 'rb'),
            as_attachment=True,
            filename=pf.original_name,
        )
