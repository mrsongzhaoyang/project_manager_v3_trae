from rest_framework import serializers

from pm_files.models import FileCategory, ProjectFile
from pm_files.utils import human_size


class FileCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FileCategory
        fields = ('id', 'name', 'slug', 'sort_order')


class ProjectFileSerializer(serializers.ModelSerializer):
    size_label = serializers.SerializerMethodField()
    category_name = serializers.CharField(source='category.name', read_only=True, allow_null=True)
    project_id = serializers.IntegerField(source='project.id', read_only=True)
    uploaded_by_name = serializers.SerializerMethodField()

    class Meta:
        model = ProjectFile
        fields = (
            'id', 'project_id', 'category_id', 'category_name', 'task_id',
            'original_name', 'size_bytes', 'size_label', 'mime_type',
            'uploaded_at', 'uploaded_by_id', 'uploaded_by_name', 'storage_path',
        )
        read_only_fields = ('storage_path', 'size_bytes', 'mime_type', 'uploaded_at', 'uploaded_by_id')

    def get_size_label(self, obj):
        return human_size(obj.size_bytes or 0)

    def get_uploaded_by_name(self, obj):
        if not obj.uploaded_by_id:
            return None
        u = obj.uploaded_by
        p = getattr(u, 'profile', None)
        return (p.display_name if p and p.display_name else None) or u.username
