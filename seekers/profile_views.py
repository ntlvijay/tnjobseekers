"""Public member profiles (/members/<handle>/) and private account hub (/accounts/profile/)."""

from __future__ import annotations

import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import DatabaseError
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache

from moderation.ratelimit import allow_rate
from pages.language import current_lang
from seekers.forms import MemberProfileForm
from seekers.models import (
    DirectThread,
    JobRequest,
    LayoffStory,
    MemberProfile,
    UserBlock,
    get_or_create_profile,
    public_display_name,
    users_blocked_between,
)

logger = logging.getLogger(__name__)


def _say(request, english, tamil):
    return tamil if current_lang(request) == "ta" else english


def public_profile(request, handle):
    profile = get_object_or_404(
        MemberProfile.objects.select_related("user"),
        handle=handle,
    )
    is_owner = request.user.is_authenticated and request.user.pk == profile.user_id
    if not profile.is_public and not is_owner:
        raise Http404()

    job_requests = list(
        JobRequest.objects.filter(author_id=profile.user_id)
        .select_related("author")
        .annotate(comment_count=Count("comments"))
        .order_by("-created_at", "-pk")[:12]
    )
    # CRITICAL PRIVACY INVARIANT: Never expose anonymous Layoff Stories on public profiles.
    public_stories = list(
        LayoffStory.objects.filter(author_id=profile.user_id, is_anonymous=False)
        .select_related("author")
        .annotate(comment_count=Count("comments", distinct=True))
        .order_by("-created_at", "-pk")[:12]
    )

    blocked = False
    existing_thread = None
    if request.user.is_authenticated and not is_owner:
        blocked = users_blocked_between(request.user.pk, profile.user_id)
        if not blocked:
            existing_thread = (
                DirectThread.objects.filter(
                    Q(requester_id=request.user.pk, recipient_id=profile.user_id)
                    | Q(requester_id=profile.user_id, recipient_id=request.user.pk),
                    status__in=(DirectThread.Status.PENDING, DirectThread.Status.ACCEPTED),
                )
                .order_by("-last_message_at")
                .first()
            )

    can_message = bool(profile.accepts_dm_requests and not is_owner and not blocked)

    response = render(
        request,
        "profiles/detail.html",
        {
            "profile": profile,
            "is_owner": is_owner,
            "job_requests": job_requests,
            "public_stories": public_stories,
            "can_message": can_message,
            "existing_thread": existing_thread,
        },
    )
    response["X-Robots-Tag"] = "noindex, follow"
    return response


@login_required
@never_cache
def my_profile(request):
    profile = get_or_create_profile(request.user)
    if request.method == "POST":
        action = (request.POST.get("action") or "").strip()
        if action == "unblock":
            raw_id = (request.POST.get("user_id") or "").strip()
            if raw_id.isdigit():
                UserBlock.objects.filter(blocker=request.user, blocked_id=int(raw_id)).delete()
                messages.success(
                    request,
                    _say(request, "Member unblocked.", "உறுப்பினர் தடை நீக்கப்பட்டது."),
                )
            return redirect("profile")

        form = MemberProfileForm(request.POST, instance=profile, user=request.user)
        if not allow_rate(request, "profile_edit"):
            form.add_error(
                None,
                _say(
                    request,
                    "Too many profile updates. Wait a few minutes and try again.",
                    "பல முறை மாற்றினீர்கள். சில நிமிடங்கள் கழித்து மீண்டும் முயலவும்.",
                ),
            )
        elif form.is_valid():
            try:
                new_name = form.cleaned_data["display_name"]
                if request.user.first_name != new_name:
                    request.user.first_name = new_name
                    request.user.save(update_fields=["first_name"])
                form.save()
            except DatabaseError:
                logger.warning("my_profile: database unavailable for user %s", request.user.pk)
                form.add_error(
                    None,
                    _say(
                        request,
                        "Could not save your profile right now. Please try again shortly.",
                        "இப்போது சுயவிவரத்தைச் சேமிக்க முடியவில்லை. சிறிது நேரத்தில் மீண்டும் முயலவும்.",
                    ),
                )
            else:
                messages.success(
                    request,
                    _say(request, "Profile updated.", "உங்கள் சுயவிவரம் புதுப்பிக்கப்பட்டது."),
                )
                return redirect("profile")
    else:
        form = MemberProfileForm(instance=profile, user=request.user)

    my_requests = list(
        JobRequest.objects.filter(author=request.user)
        .annotate(comment_count=Count("comments"))
        .order_by("-created_at", "-pk")[:20]
    )
    my_stories = list(
        LayoffStory.objects.filter(author=request.user)
        .annotate(comment_count=Count("comments", distinct=True))
        .order_by("-created_at", "-pk")[:20]
    )
    blocked_users = [
        {
            "user_id": blk.blocked_id,
            "display_name": public_display_name(blk.blocked),
        }
        for blk in UserBlock.objects.filter(blocker=request.user)
        .select_related("blocked")
        .order_by("-created_at")[:50]
    ]

    response = render(
        request,
        "profiles/account.html",
        {
            "profile": profile,
            "form": form,
            "my_requests": my_requests,
            "my_stories": my_stories,
            "blocked_users": blocked_users,
        },
    )
    response["Cache-Control"] = "private, no-store"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response
