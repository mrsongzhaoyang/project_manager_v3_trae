from django.apps import AppConfig


class PmFilesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'pm_files'

    def ready(self):
        import pm_files.signals  # noqa: F401
