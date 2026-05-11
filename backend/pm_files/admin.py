from django.contrib import admin

from pm_files.models import FileCategory, ProjectFile


@admin.register(FileCategory)
class FileCategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'slug', 'sort_order')


@admin.register(ProjectFile)
class ProjectFileAdmin(admin.ModelAdmin):
    list_display = ('id', 'original_name', 'project', 'size_bytes', 'uploaded_at')
