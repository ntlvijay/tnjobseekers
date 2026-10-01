from datetime import timedelta

from django.db.models import Prefetch
from django.urls import reverse
from django.utils import timezone

from pages.language import current_lang
from seekers.models import REACTION_EMOJIS, Comment, ThreadTyping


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
        "body": comment.body,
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


def thread_comments(post):
    return (
        post.comments.filter(parent__isnull=True)
        .select_related("author")
        .prefetch_related(
            Prefetch(
                "replies",
                queryset=Comment.objects.select_related("author").prefetch_related("reactions").order_by("created_at"),
            ),
            "reactions",
        )
        .order_by("created_at")
    )


def serialize_thread(request, post):
    lang = current_lang(request)
    typing_cutoff = timezone.now() - timedelta(seconds=8)
    typers = []
    typing_qs = ThreadTyping.objects.filter(job_request=post, updated_at__gte=typing_cutoff).select_related("user")
    if request.user.is_authenticated:
        typing_qs = typing_qs.exclude(user_id=request.user.id)
    for row in typing_qs:
        name = (row.user.first_name or row.user.username).strip()
        if name:
            typers.append(name)
    return {
        "comments": [serialize_comment(comment, request.user, lang) for comment in thread_comments(post)],
        "typing": typers,
        "viewer_id": request.user.id if request.user.is_authenticated else None,
        "can_reply": request.user.is_authenticated,
        "lang": lang,
    }
