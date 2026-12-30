"""Instant cache invalidation when job requests, comments, typing, or stories change."""

from django.core.cache import cache
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from seekers.models import (
    Comment,
    CommentReaction,
    JobRequest,
    LayoffStory,
    StoryComment,
    ThreadTyping,
)
from seekers.thread import invalidate_thread_version


def _bump_version(key: str) -> None:
    try:
        cache.incr(key)
    except ValueError:
        cache.set(key, 2, None)


@receiver([post_save, post_delete], sender=JobRequest)
def _on_job_request_change(sender, instance, **kwargs):
    cache.delete("vp:district_counts")
    cache.delete("vp:db_down")
    invalidate_thread_version(instance.pk)
    _bump_version("vp:jr_ver")
    _bump_version("vp:sitemap_ver")


@receiver([post_save, post_delete], sender=LayoffStory)
def _on_layoff_story_change(sender, instance, **kwargs):
    cache.delete("vp:db_down")
    _bump_version("vp:story_ver")
    _bump_version("vp:sitemap_ver")


@receiver([post_save, post_delete], sender=Comment)
def _on_comment_change(sender, instance, **kwargs):
    invalidate_thread_version(instance.job_request_id)
    _bump_version("vp:jr_ver")


@receiver([post_save, post_delete], sender=StoryComment)
def _on_story_comment_change(sender, instance, **kwargs):
    _bump_version("vp:story_ver")


@receiver([post_save, post_delete], sender=CommentReaction)
def _on_reaction_change(sender, instance, **kwargs):
    cached_comment = instance._state.fields_cache.get("comment")
    if cached_comment is not None:
        invalidate_thread_version(cached_comment.job_request_id)
        return
    comment_id = getattr(instance, "comment_id", None)
    if comment_id:
        job_request_id = (
            Comment.objects.filter(pk=comment_id)
            .values_list("job_request_id", flat=True)
            .first()
        )
        invalidate_thread_version(job_request_id)


@receiver([post_save, post_delete], sender=ThreadTyping)
def _on_typing_change(sender, instance, **kwargs):
    invalidate_thread_version(instance.job_request_id)
