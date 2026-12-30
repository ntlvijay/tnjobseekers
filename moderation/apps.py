from django.apps import AppConfig
from django.db.models.signals import post_delete, post_save


class ModerationConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "moderation"
    verbose_name = "Moderation"

    def ready(self):
        from moderation.cache import invalidate_blocked_phrases_cache
        from moderation.models import BlockedPhrase

        post_save.connect(
            invalidate_blocked_phrases_cache,
            sender=BlockedPhrase,
            dispatch_uid="vp_blocked_phrase_save",
        )
        post_delete.connect(
            invalidate_blocked_phrases_cache,
            sender=BlockedPhrase,
            dispatch_uid="vp_blocked_phrase_delete",
        )
