from datetime import timedelta

from django.core.cache import cache
from django.db.models import Count, Max, Prefetch
from django.urls import reverse
from django.utils import timezone

from pages.language import current_lang
from seekers.models import REACTION_EMOJIS, Comment, CommentReaction, ThreadTyping, public_display_name

TYPING_WINDOW = timedelta(seconds=8)
THREAD_VERSION_TTL = 5


def invalidate_thread_version(post_id: int) -> None:
    if post_id:
        cache.delete(f"vp:tver:{post_id}")


def relative_time(dt, lang="en"):
    if not dt:
        return ""
    seconds = max(0, int((timezone.now() - dt).total_seconds()))
    tamil = lang == "ta"
    if seconds < 45:
        return "இப்போது" if tamil else "Just now"
    if seconds < 90:
        return "1 நிமிடத்திற்கு முன்" if tamil else "1 minute ago"
    if seconds < 3600:
        mins = seconds // 60
        return f"{mins} நிமிடங்களுக்கு முன்" if tamil else f"{mins} minutes ago"
    if seconds < 5400:
        return "1 மணி நேரத்திற்கு முன்" if tamil else "1 hour ago"
    if seconds < 86400:
        hours = seconds // 3600
        return f"{hours} மணி நேரத்திற்கு முன்" if tamil else f"{hours} hours ago"
    if seconds < 172800:
        return "நேற்று" if tamil else "Yesterday"
    days = seconds // 86400
    if days < 30:
        return f"{days} நாட்களுக்கு முன்" if tamil else f"{days} days ago"
    return timezone.localtime(dt).strftime("%d %b %Y")


def _reaction_rows(comment, user):
    counts = {emoji: 0 for emoji in REACTION_EMOJIS}
    mine = set()
    for row in comment.reactions.all():
        if row.emoji in counts:
            counts[row.emoji] += 1
            if user.is_authenticated and row.user_id == user.id:
                mine.add(row.emoji)
    return [{"emoji": emoji, "count": counts[emoji], "mine": emoji in mine} for emoji in REACTION_EMOJIS]


def serialize_comment(comment, user, lang, include_replies=True):
    payload = {
        "id": comment.pk,
        "parent_id": comment.parent_id,
        "body": comment.public_body,
        "author_name": comment.author_name,
        "author_id": comment.author_id,
        "initials": comment.initials,
        "avatar": comment.avatar_hex,
        "created_iso": comment.created_at.isoformat(),
        "created_label": relative_time(comment.created_at, lang),
        "mine": user.is_authenticated and comment.author_id == user.id,
        "delete_url": reverse("seekers:comment-delete", args=[comment.pk]) if user.is_authenticated and comment.author_id == user.id else "",
        "report_url": reverse("seekers:comment-report", args=[comment.pk]) if user.is_authenticated and comment.author_id != user.id else "",
        "reactions": _reaction_rows(comment, user),
    }
    if include_replies:
        payload["replies"] = [
            serialize_comment(reply, user, lang, include_replies=False) for reply in comment.replies.all()
        ]
    else:
        payload["replies"] = []
    return payload


_AUTHOR_DEFER = ("author__password", "author__email", "author__last_login", "author__date_joined")
_USER_DEFER = ("user__password", "user__email", "user__last_login", "user__date_joined")


def thread_comments(post):
    return (
        post.comments.filter(parent__isnull=True)
        .select_related("author")
        .defer(*_AUTHOR_DEFER)
        .prefetch_related(
            Prefetch(
                "replies",
                queryset=Comment.objects.select_related("author")
                .defer(*_AUTHOR_DEFER)
                .prefetch_related("reactions")
                .order_by("created_at"),
            ),
            "reactions",
        )
        .order_by("created_at")
    )


def _stamp(dt):
    return int(dt.timestamp() * 1_000_000) if dt else 0


def thread_version(post):
    """Cheap micro-cached fingerprint so unchanged polls return 304 with minimal DB load."""
    cache_key = f"vp:tver:{post.pk}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached
    typing_cutoff = timezone.now() - TYPING_WINDOW
    comments = Comment.objects.filter(job_request=post).aggregate(
        n=Count("pk"), latest=Max("created_at"), edited=Max("updated_at")
    )
    reacts = CommentReaction.objects.filter(comment__job_request=post).aggregate(
        n=Count("pk"), latest=Max("created_at")
    )
    typing = ThreadTyping.objects.filter(job_request=post, updated_at__gte=typing_cutoff).aggregate(
        n=Count("pk"), latest=Max("updated_at")
    )
    version = (
        f"{comments['n']}:{_stamp(comments['latest'])}:{_stamp(comments['edited'])}:"
        f"{reacts['n']}:{_stamp(reacts['latest'])}:"
        f"{typing['n']}:{_stamp(typing['latest'])}"
    )
    cache.set(cache_key, version, THREAD_VERSION_TTL)
    return version


def thread_etag(request, post, version=None):
    version = version or thread_version(post)
    viewer = request.user.pk if request.user.is_authenticated else 0
    return f'W/"t{post.pk}-{version}-{viewer}-{current_lang(request)}"'


def etag_matches(request, etag):
    incoming = (request.headers.get("If-None-Match") or request.META.get("HTTP_IF_NONE_MATCH") or "").strip()
    return bool(incoming) and etag in incoming


def serialize_thread(request, post):
    lang = current_lang(request)
    typing_cutoff = timezone.now() - TYPING_WINDOW
    typers = []
    typing_qs = (
        ThreadTyping.objects.filter(job_request=post, updated_at__gte=typing_cutoff)
        .select_related("user")
        .defer(*_USER_DEFER)
    )
    if request.user.is_authenticated:
        typing_qs = typing_qs.exclude(user_id=request.user.id)
    for row in typing_qs:
        name = public_display_name(row.user)
        if name:
            typers.append(name)
    return {
        "comments": [serialize_comment(comment, request.user, lang) for comment in thread_comments(post)],
        "typing": typers,
        "viewer_id": request.user.id if request.user.is_authenticated else None,
        "can_reply": request.user.is_authenticated,
        "lang": lang,
    }
