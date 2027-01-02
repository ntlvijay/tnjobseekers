"""Consent-first direct messaging: Message Requests -> Accept -> Private 1-on-1 Chat."""

from __future__ import annotations

import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db import DatabaseError, IntegrityError, transaction
from django.db.models import F, Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from moderation.models import ContentReport
from moderation.ratelimit import allow_rate
from pages.cache_utils import db_circuit_open, trip_db_circuit
from pages.language import current_lang
from seekers.dm_emails import notify_dm_accepted, notify_new_dm_request
from seekers.forms import DirectMessageForm, DirectRequestForm, ReportForm
from seekers.models import (
    DirectMessage,
    DirectThread,
    JobRequest,
    MemberProfile,
    UserBlock,
    avatar_color,
    author_initials,
    get_or_create_profile,
    public_display_name,
    users_blocked_between,
)
from seekers.signals import invalidate_dm_unread

logger = logging.getLogger(__name__)
DM_UNREAD_CACHE_TTL = 60


def _say(request, english, tamil):
    return tamil if current_lang(request) == "ta" else english


def _private_headers(response):
    response["Cache-Control"] = "private, no-store"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response


def _dm_json(payload, status=200):
    return _private_headers(JsonResponse(payload, status=status))


def _wants_json(request):
    return "application/json" in request.headers.get("Accept", "")


def dm_unread_count_for(user) -> int:
    """Cached unread thread count for signed-in users; 0 DB queries for guests."""
    if not getattr(user, "is_authenticated", False):
        return 0
    uid = user.pk
    key = f"vp:dm_unread:u{uid}"
    cached = cache.get(key)
    if cached is not None:
        return int(cached)
    if db_circuit_open():
        return 0
    try:
        # Incoming pending requests OR accepted chats with unread messages from the other person.
        pending_unread = Q(
            recipient_id=uid,
            status=DirectThread.Status.PENDING,
        ) & (Q(recipient_last_read_at__isnull=True) | Q(last_message_at__gt=F("recipient_last_read_at")))
        accepted_as_recipient = Q(
            recipient_id=uid,
            status=DirectThread.Status.ACCEPTED,
        ) & ~Q(last_message_sender_id=uid) & (
            Q(recipient_last_read_at__isnull=True) | Q(last_message_at__gt=F("recipient_last_read_at"))
        )
        accepted_as_requester = Q(
            requester_id=uid,
            status=DirectThread.Status.ACCEPTED,
        ) & ~Q(last_message_sender_id=uid) & (
            Q(requester_last_read_at__isnull=True) | Q(last_message_at__gt=F("requester_last_read_at"))
        )
        count = DirectThread.objects.filter(
            pending_unread | accepted_as_recipient | accepted_as_requester
        ).count()
    except DatabaseError:
        trip_db_circuit()
        logger.warning("dm_unread_count_for: database unavailable for user %s", uid)
        return 0
    cache.set(key, count, DM_UNREAD_CACHE_TTL)
    return count


def _thread_card(thread, viewer):
    other = thread.other_user(viewer)
    other_profile = getattr(other, "profile", None)
    other_name = public_display_name(other)
    return {
        "thread": thread,
        "other": other,
        "other_name": other_name,
        "other_initials": author_initials(other_name),
        "other_avatar": avatar_color(other.pk),
        "other_profile": other_profile,
        "unread": thread.is_unread_for(viewer),
    }


@login_required
@never_cache
def inbox(request):
    tab = (request.GET.get("tab") or "active").strip()
    if tab not in {"active", "requests", "sent"}:
        tab = "active"
    uid = request.user.pk
    base_qs = DirectThread.objects.select_related(
        "requester",
        "requester__profile",
        "recipient",
        "recipient__profile",
        "job_request",
    ).filter(Q(requester_id=uid) | Q(recipient_id=uid))

    all_threads = list(base_qs.order_by("-last_message_at", "-id")[:100])
    active_items = []
    request_items = []
    sent_items = []
    for t in all_threads:
        card = _thread_card(t, request.user)
        if t.status == DirectThread.Status.ACCEPTED:
            active_items.append(card)
        elif t.status == DirectThread.Status.PENDING and t.recipient_id == uid:
            request_items.append(card)
        elif t.status == DirectThread.Status.PENDING and t.requester_id == uid:
            sent_items.append(card)

    # Default smoothly to incoming requests if user has pending requests and no active chats yet.
    if not request.GET.get("tab") and not active_items and request_items:
        tab = "requests"

    return _private_headers(
        render(
            request,
            "dm/inbox.html",
            {
                "tab": tab,
                "active_items": active_items,
                "request_items": request_items,
                "sent_items": sent_items,
            },
        )
    )


def _find_existing_thread(sender, recipient, job_request=None):
    # First check exact context (same job request or direct profile), then any active chat between the pair.
    if job_request is not None:
        exact = DirectThread.objects.filter(
            Q(requester=sender, recipient=recipient, job_request=job_request)
            | Q(requester=recipient, recipient=sender, job_request=job_request)
        ).first()
        if exact:
            return exact
    else:
        exact = DirectThread.objects.filter(
            Q(requester=sender, recipient=recipient, job_request__isnull=True)
            | Q(requester=recipient, recipient=sender, job_request__isnull=True)
        ).first()
        if exact:
            return exact
    return (
        DirectThread.objects.filter(
            Q(requester=sender, recipient=recipient) | Q(requester=recipient, recipient=sender),
            status=DirectThread.Status.ACCEPTED,
        )
        .order_by("-last_message_at")
        .first()
    )


def _handle_start_request(request, recipient, job_request=None):
    if recipient.pk == request.user.pk:
        messages.info(
            request,
            _say(request, "You cannot send a message request to yourself.", "உங்களுக்கு நீங்களே செய்தி அனுப்ப முடியாது."),
        )
        return redirect(job_request.get_absolute_url() if job_request else "dm:inbox")

    recipient_profile = get_or_create_profile(recipient)
    if users_blocked_between(request.user.pk, recipient.pk) or not recipient_profile.accepts_dm_requests:
        messages.warning(
            request,
            _say(
                request,
                "This member is not accepting new message requests right now.",
                "இந்த உறுப்பினர் தற்போது புதிய செய்திக் கோரிக்கைகளை ஏற்கவில்லை.",
            ),
        )
        return redirect(job_request.get_absolute_url() if job_request else recipient_profile.get_absolute_url())

    existing = _find_existing_thread(request.user, recipient, job_request=job_request)
    if existing:
        if existing.status in (DirectThread.Status.PENDING, DirectThread.Status.ACCEPTED):
            return redirect(existing.get_absolute_url())
        messages.warning(
            request,
            _say(
                request,
                "A previous message request to this member was declined or closed.",
                "இந்த உறுப்பினருக்கான முந்தைய செய்திக் கோரிக்கை நிராகரிக்கப்பட்டது அல்லது மூடப்பட்டது.",
            ),
        )
        return redirect("dm:inbox")

    form = DirectRequestForm(request.POST or None)
    form.fields["body"].widget.attrs["placeholder"] = _say(
        request,
        "Introduce yourself briefly (company/studio, role, location). Do not include phone numbers yet — you can share them once accepted.",
        "உங்களைச் சுருக்கமாக அறிமுகப்படுத்துங்கள் (நிறுவனம், பணி, இடம்). கோரிக்கை ஏற்கப்பட்ட பின்பே தொலைபேசி எண்ணைப் பகிரலாம்.",
    )
    if request.method == "POST":
        if not allow_rate(request, "dm_request"):
            form.add_error(
                None,
                _say(
                    request,
                    "Daily limit reached (5 new message requests per day). Try again tomorrow.",
                    "தினசரி வரம்பு முடிந்தது (ஒரு நாளைக்கு 5 புதிய கோரிக்கைகள்). நாளை மீண்டும் முயலவும்.",
                ),
            )
        elif form.is_valid():
            body = form.cleaned_data["body"].strip()
            now = timezone.now()
            preview = " ".join(body.split())[:140]
            try:
                with transaction.atomic():
                    thread = DirectThread.objects.create(
                        requester=request.user,
                        recipient=recipient,
                        job_request=job_request,
                        status=DirectThread.Status.PENDING,
                        requester_last_read_at=now,
                        last_message_at=now,
                        last_message_sender=request.user,
                        last_message_preview=preview,
                    )
                    DirectMessage.objects.create(
                        thread=thread,
                        sender=request.user,
                        body=body,
                    )
            except ValidationError as exc:
                for field, errs in exc.message_dict.items():
                    target_field = field if field in form.fields else None
                    for err in errs:
                        form.add_error(target_field, err)
            except IntegrityError:
                again = _find_existing_thread(request.user, recipient, job_request=job_request)
                if again:
                    return redirect(again.get_absolute_url())
                form.add_error(None, _say(request, "Request already sent.", "கோரிக்கை ஏற்கனவே அனுப்பப்பட்டது."))
            except DatabaseError:
                logger.warning("start_dm_request: database unavailable")
                form.add_error(
                    None,
                    _say(
                        request,
                        "Could not send your message request right now. Please try again shortly.",
                        "இப்போது செய்திக் கோரிக்கையை அனுப்ப முடியவில்லை. சிறிது நேரத்தில் மீண்டும் முயலவும்.",
                    ),
                )
            else:
                invalidate_dm_unread(request.user.pk, recipient.pk)
                notify_new_dm_request(request, thread, preview)
                messages.success(
                    request,
                    _say(
                        request,
                        "Message request sent. You can continue chatting once they accept.",
                        "செய்திக் கோரிக்கை அனுப்பப்பட்டது. அவர்கள் ஏற்றவுடன் உரையாடலைத் தொடரலாம்.",
                    ),
                )
                return redirect(thread.get_absolute_url())

    return _private_headers(
        render(
            request,
            "dm/new_request.html",
            {
                "form": form,
                "recipient": recipient,
                "recipient_profile": recipient_profile,
                "job_request": job_request,
            },
        )
    )


@login_required
@never_cache
def start_request_for_post(request, slug):
    post = get_object_or_404(JobRequest.objects.select_related("author"), slug=slug)
    if post.is_hired:
        messages.info(
            request,
            _say(
                request,
                "This job request is already marked as hired.",
                "இந்த வேலைத் தேவை ஏற்கனவே 'வேலை கிடைத்தது' எனக் குறிக்கப்பட்டுள்ளது.",
            ),
        )
        return redirect(post.get_absolute_url())
    return _handle_start_request(request, post.author, job_request=post)


@login_required
@never_cache
def start_request_for_member(request, handle):
    profile = get_object_or_404(MemberProfile.objects.select_related("user"), handle=handle)
    if not profile.is_public and request.user.pk != profile.user_id:
        raise Http404()
    return _handle_start_request(request, profile.user, job_request=None)


def _get_participant_thread(user, public_id):
    thread = get_object_or_404(
        DirectThread.objects.select_related(
            "requester",
            "requester__profile",
            "recipient",
            "recipient__profile",
            "job_request",
        ),
        public_id=public_id,
    )
    if not thread.is_participant(user):
        raise Http404()
    return thread


def _serialize_dm(msg, viewer_id):
    return {
        "id": msg.pk,
        "mine": msg.sender_id == viewer_id,
        "sender_name": public_display_name(msg.sender),
        "body": msg.body,
        "created_at": timezone.localtime(msg.created_at).strftime("%d %b, %I:%M %p"),
    }


@login_required
@never_cache
def thread_detail(request, public_id):
    thread = _get_participant_thread(request.user, public_id)
    other = thread.other_user(request.user)
    other_profile = getattr(other, "profile", None)
    is_recipient = request.user.pk == thread.recipient_id
    blocked = users_blocked_between(request.user.pk, other.pk)
    can_reply = thread.status == DirectThread.Status.ACCEPTED and not blocked

    if thread.mark_read_for(request.user):
        invalidate_dm_unread(request.user.pk)

    form = DirectMessageForm(request.POST or None if request.method == "POST" else None)
    form.fields["body"].widget.attrs["placeholder"] = _say(
        request,
        "Write a private message… (phone numbers are allowed here)",
        "தனிப்பட்ட செய்தியை எழுதுங்கள்… (இங்கு தொலைபேசி எண் பகிரலாம்)",
    )

    if request.method == "POST":
        if not can_reply:
            err = _say(
                request,
                "Replies are only enabled after the request is accepted.",
                "கோரிக்கை ஏற்கப்பட்ட பின்பே பதிலளிக்க முடியும்.",
            )
            if _wants_json(request):
                return _dm_json({"ok": False, "error": err}, status=403)
            messages.warning(request, err)
            return redirect(thread.get_absolute_url())
        if not allow_rate(request, "dm_send"):
            err = _say(
                request,
                "You are sending messages too quickly. Wait a minute and try again.",
                "மிக வேகமாக செய்தி அனுப்புகிறீர்கள். ஒரு நிமிடம் கழித்து முயலவும்.",
            )
            if _wants_json(request):
                resp = _dm_json({"ok": False, "error": err}, status=429)
                resp["Retry-After"] = "60"
                return resp
            form.add_error(None, err)
        elif form.is_valid():
            body = form.cleaned_data["body"].strip()
            now = timezone.now()
            preview = " ".join(body.split())[:140]
            try:
                with transaction.atomic():
                    msg = DirectMessage.objects.create(
                        thread=thread,
                        sender=request.user,
                        body=body,
                    )
                    update = {
                        "last_message_at": now,
                        "last_message_sender": request.user,
                        "last_message_preview": preview,
                        "updated_at": now,
                    }
                    if request.user.pk == thread.requester_id:
                        update["requester_last_read_at"] = now
                    else:
                        update["recipient_last_read_at"] = now
                    DirectThread.objects.filter(pk=thread.pk).update(**update)
            except ValidationError as exc:
                for field, errs in exc.message_dict.items():
                    target_field = field if field in form.fields else None
                    for err in errs:
                        form.add_error(target_field, err)
                if _wants_json(request):
                    return _dm_json({"ok": False, "errors": form.errors.get_json_data()}, status=400)
            except DatabaseError:
                logger.warning("dm thread_detail: failed to save message in %s", thread.pk)
                err = _say(
                    request,
                    "Could not send message right now. Try again shortly.",
                    "இப்போது செய்தி அனுப்ப முடியவில்லை. சிறிது நேரத்தில் முயலவும்.",
                )
                if _wants_json(request):
                    return _dm_json({"ok": False, "error": err}, status=503)
                form.add_error(None, err)
            else:
                invalidate_dm_unread(thread.requester_id, thread.recipient_id)
                if _wants_json(request):
                    return _dm_json({"ok": True, "message": _serialize_dm(msg, request.user.pk)})
                return redirect(thread.get_absolute_url())
        elif _wants_json(request):
            return _dm_json({"ok": False, "errors": form.errors.get_json_data()}, status=400)

    chat_messages = list(
        thread.messages.select_related("sender").order_by("created_at", "id")[:200]
    )
    last_id = chat_messages[-1].pk if chat_messages else 0

    return _private_headers(
        render(
            request,
            "dm/thread.html",
            {
                "thread": thread,
                "other": other,
                "other_name": public_display_name(other),
                "other_initials": author_initials(public_display_name(other)),
                "other_avatar": avatar_color(other.pk),
                "other_profile": other_profile,
                "is_recipient": is_recipient,
                "blocked": blocked,
                "can_reply": can_reply,
                "chat_messages": chat_messages,
                "last_id": last_id,
                "form": form,
            },
        )
    )


@login_required
@require_POST
@never_cache
def thread_accept(request, public_id):
    thread = _get_participant_thread(request.user, public_id)
    if request.user.pk != thread.recipient_id or thread.status != DirectThread.Status.PENDING:
        raise Http404()
    other = thread.other_user(request.user)
    if users_blocked_between(request.user.pk, other.pk):
        messages.warning(request, _say(request, "Unblock this member before accepting.", "ஏற்பதற்கு முன் தடையை நீக்கவும்."))
        return redirect("dm:inbox")
    now = timezone.now()
    thread.status = DirectThread.Status.ACCEPTED
    thread.accepted_at = now
    thread.recipient_last_read_at = now
    thread.save(update_fields=["status", "accepted_at", "recipient_last_read_at", "updated_at"])
    invalidate_dm_unread(thread.requester_id, thread.recipient_id)
    notify_dm_accepted(request, thread)
    messages.success(
        request,
        _say(
            request,
            "Request accepted. You can now exchange messages and contact details privately.",
            "கோரிக்கை ஏற்கப்பட்டது. இப்போது தனிப்பட்ட முறையில் செய்திகளையும் தொடர்பு விவரங்களையும் பகிரலாம்.",
        ),
    )
    return redirect(thread.get_absolute_url())


@login_required
@require_POST
@never_cache
def thread_decline(request, public_id):
    thread = _get_participant_thread(request.user, public_id)
    if request.user.pk != thread.recipient_id or thread.status != DirectThread.Status.PENDING:
        raise Http404()
    now = timezone.now()
    thread.status = DirectThread.Status.DECLINED
    thread.recipient_last_read_at = now
    thread.save(update_fields=["status", "recipient_last_read_at", "updated_at"])
    invalidate_dm_unread(thread.requester_id, thread.recipient_id)
    messages.info(
        request,
        _say(request, "Message request declined.", "செய்திக் கோரிக்கை நிராகரிக்கப்பட்டது."),
    )
    return redirect("dm:inbox")


@login_required
@require_POST
@never_cache
def thread_block(request, public_id):
    thread = _get_participant_thread(request.user, public_id)
    if not allow_rate(request, "dm_block"):
        messages.warning(request, _say(request, "Too many block actions. Wait a moment.", "சிறிது நேரம் கழித்து முயலவும்."))
        return redirect("dm:inbox")
    other = thread.other_user(request.user)
    UserBlock.objects.get_or_create(blocker=request.user, blocked=other)
    if thread.status != DirectThread.Status.CLOSED:
        thread.status = DirectThread.Status.CLOSED
        thread.save(update_fields=["status", "updated_at"])
    invalidate_dm_unread(thread.requester_id, thread.recipient_id)
    messages.success(
        request,
        _say(
            request,
            "Member blocked and chat closed. You can manage blocked members in your profile.",
            "உறுப்பினர் தடை செய்யப்பட்டு உரையாடல் மூடப்பட்டது. சுயவிவரத்தில் தடைகளை நிர்வகிக்கலாம்.",
        ),
    )
    return redirect("dm:inbox")


@login_required
@never_cache
def thread_report(request, public_id):
    thread = _get_participant_thread(request.user, public_id)
    other = thread.other_user(request.user)
    form = ReportForm(request.POST or None)
    if request.method == "POST":
        if not allow_rate(request, "report"):
            form.add_error(None, _say(request, "Too many reports. Wait a bit.", "சிறிது நேரம் கழித்து முயலவும்."))
        elif form.is_valid():
            ContentReport.objects.get_or_create(
                reporter=request.user,
                direct_thread=thread,
                defaults={
                    "reason": form.cleaned_data["reason"],
                    "detail": form.cleaned_data.get("detail", ""),
                },
            )
            if request.POST.get("also_block") == "1":
                UserBlock.objects.get_or_create(blocker=request.user, blocked=other)
                thread.status = DirectThread.Status.CLOSED
                thread.save(update_fields=["status", "updated_at"])
                invalidate_dm_unread(thread.requester_id, thread.recipient_id)
            messages.success(
                request,
                _say(request, "Report sent for moderation review.", "உங்கள் புகார் ஆய்வுக்கு அனுப்பப்பட்டது."),
            )
            return redirect("dm:inbox")
    return _private_headers(
        render(
            request,
            "dm/report.html",
            {
                "thread": thread,
                "other_name": public_display_name(other),
                "form": form,
            },
        )
    )


@login_required
@never_cache
def thread_poll(request, public_id):
    if not allow_rate(request, "dm_poll"):
        resp = _dm_json({"ok": False, "error": "rate"}, status=429)
        resp["Retry-After"] = "60"
        return resp
    thread = _get_participant_thread(request.user, public_id)
    raw_after = (request.GET.get("after") or "0").strip()
    after_id = int(raw_after) if raw_after.isdigit() else 0
    msgs = list(
        thread.messages.filter(pk__gt=after_id)
        .select_related("sender")
        .order_by("created_at", "id")[:50]
    )
    if msgs and thread.mark_read_for(request.user):
        invalidate_dm_unread(request.user.pk)
    return _dm_json(
        {
            "ok": True,
            "status": thread.status,
            "messages": [_serialize_dm(m, request.user.pk) for m in msgs],
        }
    )
