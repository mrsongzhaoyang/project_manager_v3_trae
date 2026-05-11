from django.conf import settings
from django.db import models

from projects.models import Project
from tasks.models import Task


class FileCategory(models.Model):
    """文件分类 —— database-design.md §10"""

    name = models.CharField('分类名称', max_length=64, unique=True)
    slug = models.SlugField('英文标识', max_length=64, unique=True)
    sort_order = models.IntegerField('排序', default=0)

    class Meta:
        db_table = 'files_file_category'
        verbose_name = '文件分类'
        verbose_name_plural = verbose_name
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.name


class ProjectFile(models.Model):
    """项目文件 —— database-design.md §11"""

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='files',
        verbose_name='项目',
    )
    category = models.ForeignKey(
        FileCategory,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='files',
        verbose_name='分类',
    )
    task = models.ForeignKey(
        Task,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='attachments',
        verbose_name='关联任务',
    )
    original_name = models.CharField('原始文件名', max_length=255)
    storage_path = models.CharField('存储路径', max_length=512)
    size_bytes = models.BigIntegerField('大小(字节)', default=0)
    mime_type = models.CharField('MIME', max_length=128, blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='uploaded_files',
        verbose_name='上传人',
    )
    uploaded_at = models.DateTimeField('上传时间', auto_now_add=True)

    class Meta:
        db_table = 'files_project_file'
        verbose_name = '项目文件'
        verbose_name_plural = verbose_name
        indexes = [
            models.Index(fields=['project'], name='idx_files_project_file_project'),
            models.Index(fields=['task'], name='idx_files_project_file_task'),
        ]
