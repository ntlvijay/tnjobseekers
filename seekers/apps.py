from django.apps import AppConfig


class SeekersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "seekers"
    verbose_name = "Job requests"

    def ready(self):
        import seekers.signals  # noqa: F401
