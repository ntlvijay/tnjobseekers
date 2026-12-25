"""Instant cache invalidation when job requests, comments, typing, or stories change."""

from django.core.cache import cache
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from seekers.models import Comment, CommentReaction, JobRequest, LayoffStory, ThreadTyping


def _bump_sitemap():
    try:
        cache.incr("vp:sitemap_ver")
    except ValueError:
        cache.set("vp:sitemap_ver", 2, None)


@receiver([post_save, post_delete], sender=JobRequest)
def _on_job_request_change(sender, instance, **kwargs):
    cache.delete("vp:district_counts")
    if instance.pk:
        cache.delete(f"vp:tver:{instance.pk}")
    _bump_sitemap()


@receiver([post_save, post_delete], sender=LayoffStory)
def _on_layoff_story_change(sender, instance, **kwargs):
    _bump_sitemap()


@receiver([post_save, post_delete], sender=Comment)
def _on_comment_change(sender, instance, **kwargs):
    if instance.job_request_id:
        cache.delete(f"vp:tver:{instance.job_request_id}")


@receiver([post_save, post_delete], sender=CommentReaction)
def _on_reaction_change(sender, instance, **kwargs):
    comment_id = getattr(instance, "comment_id", None)
    if comment_id:
        job_request_id = (
            Comment.objects.filter(pk=comment_id)
            .values_list("job_request_id", flat=True)
            .first()
        )
        if job_request_id:
            cache.delete(f"vp:tver:{job_request_id}")


@receiver([post_save, post_delete], sender=ThreadTyping)
def _on_typing_change(sender, instance, **kwargs):
    if instance.job_request_id:
        cache.delete(f"vp:tver:{instance.job_request_id}")
