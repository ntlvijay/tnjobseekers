"""Fail-safe bilingual transactional email alerts for Consent-First Direct Messages."""

from __future__ import annotations

import logging

from django.conf import settings
from django.core.mail import send_mail

from seekers.models import get_or_create_profile, public_display_name

logger = logging.getLogger(__name__)


def _smtp_ready() -> bool:
    return bool(getattr(settings, "EMAIL_RESET_CONFIGURED", False))


def _can_email_user(user) -> bool:
    email = (getattr(user, "email", "") or "").strip()
    if not email or "@" not in email:
        return False
    profile = getattr(user, "profile", None) or get_or_create_profile(user)
    return bool(profile.email_dm_alerts)


def notify_new_dm_request(request, thread, preview_text: str) -> bool:
    """Alert recipient when a new Message Request arrives (no-op until SMTP is configured)."""
    if not _smtp_ready():
        return False
    recipient = thread.recipient
    if not _can_email_user(recipient):
        return False
    sender_name = public_display_name(thread.requester)
    thread_url = request.build_absolute_uri(thread.get_absolute_url())
    snippet = " ".join((preview_text or "").split())[:160]
    subject = f"[வேலைPechu] New message request from {sender_name}"
    body = (
        f"Hi {public_display_name(recipient)},\n\n"
        f"{sender_name} sent you a private message request on வேலைPechu:\n"
        f"\"{snippet}\"\n\n"
        f"Review and accept or decline safely here:\n{thread_url}\n\n"
        f"---\n"
        f"வணக்கம் {public_display_name(recipient)},\n"
        f"{sender_name} உங்களுக்கு வேலைPechu-இல் தனிப்பட்ட செய்திக் கோரிக்கை அனுப்பியுள்ளார்.\n"
        f"இங்கு சென்று ஏற்றுக்கொள்ளலாம் அல்லது நிராகரிக்கலாம்: {thread_url}\n\n"
        f"Safety reminder: Never pay registration fees or share OTPs.\n"
        f"Manage email alerts anytime in your Profile settings."
    )
    try:
        send_mail(
            subject,
            body,
            getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@velaipechu.com"),
            [recipient.email.strip()],
            fail_silently=True,
        )
        return True
    except Exception:  # noqa: BLE001
        logger.warning("dm_emails: failed to notify recipient %s", recipient.pk)
        return False


def notify_dm_accepted(request, thread) -> bool:
    """Alert requester when recipient accepts their Message Request."""
    if not _smtp_ready():
        return False
    requester = thread.requester
    if not _can_email_user(requester):
        return False
    recipient_name = public_display_name(thread.recipient)
    thread_url = request.build_absolute_uri(thread.get_absolute_url())
    subject = f"[வேலைPechu] {recipient_name} accepted your message request"
    body = (
        f"Hi {public_display_name(requester)},\n\n"
        f"{recipient_name} accepted your message request on வேலைPechu. "
        f"You can now reply and share contact details privately:\n{thread_url}\n\n"
        f"---\n"
        f"வணக்கம் {public_display_name(requester)},\n"
        f"{recipient_name} உங்கள் செய்திக் கோரிக்கையை ஏற்றுக்கொண்டார். "
        f"இப்போது தனிப்பட்ட உரையாடலைத் தொடரலாம்: {thread_url}\n"
    )
    try:
        send_mail(
            subject,
            body,
            getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@velaipechu.com"),
            [requester.email.strip()],
            fail_silently=True,
        )
        return True
    except Exception:  # noqa: BLE001
        logger.warning("dm_emails: failed to notify requester %s", requester.pk)
        return False
