"""Google Identity Services (One-Tap & 'Continue with Google') server-side sign-in."""

from __future__ import annotations

import json
import logging
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from moderation.ratelimit import allow_rate
from pages.language import current_lang
from pages.seo import localize_path

logger = logging.getLogger(__name__)

TOKENINFO_URL = "https://oauth2.googleapis.com/tokeninfo"
VALID_ISSUERS = {"accounts.google.com", "https://accounts.google.com"}


class GoogleAuthError(ValueError):
    """Raised when a Google ID token fails verification."""


def verify_google_id_token(credential: str, expected_client_id: str) -> dict:
    """Verify a signed Google ID token via Google's official tokeninfo endpoint."""
    token = (credential or "").strip()
    if not token or len(token) > 8192 or "." not in token:
        raise GoogleAuthError("invalid_token")

    query = urllib.parse.urlencode({"id_token": token})
    req = urllib.request.Request(
        f"{TOKENINFO_URL}?{query}",
        headers={"Accept": "application/json", "User-Agent": "VelaiPechu/1.0"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            if resp.status != 200:
                raise GoogleAuthError("verify_failed")
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        logger.warning("Google tokeninfo verification failed: %s", exc)
        raise GoogleAuthError("verify_failed") from exc

    aud = (data.get("aud") or "").strip()
    iss = (data.get("iss") or "").strip()
    email = (data.get("email") or "").strip().lower()
    email_verified = str(data.get("email_verified", "")).lower() == "true"
    try:
        exp = int(data.get("exp") or 0)
    except (TypeError, ValueError):
        exp = 0

    if aud != expected_client_id:
        raise GoogleAuthError("wrong_audience")
    if iss not in VALID_ISSUERS:
        raise GoogleAuthError("wrong_issuer")
    if not email or "@" not in email or not email_verified:
        raise GoogleAuthError("unverified_email")
    if exp <= int(time.time()):
        raise GoogleAuthError("expired_token")

    display_name = (data.get("given_name") or data.get("name") or email.split("@", 1)[0]).strip()
    return {
        "email": email,
        "name": display_name[:30],
        "sub": (data.get("sub") or "").strip(),
    }


def _safe_redirect(request, candidate: str | None, lang: str = "en") -> str:
    default_url = localize_path(reverse("seekers:list"), lang)
    raw = (candidate or "").strip()
    if raw and url_has_allowed_host_and_scheme(
        url=raw,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        parsed = urllib.parse.urlsplit(raw)
        if not parsed.path.startswith("/accounts/"):
            return raw
    return default_url


def _get_or_create_google_user(profile: dict):
    """Fetch an existing member by email/username or safely create one under concurrency."""
    User = get_user_model()
    email = profile["email"]
    username_base = email[:150]

    def _find_existing():
        return (
            User.objects.filter(email__iexact=email).first()
            or User.objects.filter(username__iexact=email).first()
            or User.objects.filter(username__iexact=username_base).first()
        )

    user = _find_existing()
    if user is not None:
        return user, False

    candidate_username = username_base
    for attempt in range(3):
        try:
            with transaction.atomic():
                user = User(
                    username=candidate_username,
                    email=email,
                    first_name=profile["name"] or "Member",
                    is_active=True,
                )
                user.set_unusable_password()
                user.save()
            return user, True
        except IntegrityError:
            existing = _find_existing()
            if existing is not None and (
                (existing.email or "").strip().lower() == email
                or (existing.username or "").strip().lower() == email
            ):
                return existing, False
            # Rare username collision on truncated long email — append short random suffix.
            suffix = secrets.token_hex(4)
            candidate_username = f"{email[:140]}-{suffix}"
            if attempt == 2:
                raise
    return _find_existing(), False


@require_GET
@never_cache
@ensure_csrf_cookie
def google_csrf(request):
    """Issue a fresh CSRF token on demand for One-Tap sign-in from cached public pages."""
    return JsonResponse({"csrfToken": get_token(request)})


@require_POST
@never_cache
def google_sign_in(request):
    """Verify Google One-Tap / Continue with Google credential and sign in or create account."""
    wants_json = "application/json" in (request.META.get("HTTP_ACCEPT") or "") or (
        request.content_type or ""
    ).startswith("application/json")
    lang = current_lang(request)

    def _fail(msg_en: str, msg_ta: str, status: int = 400):
        msg = msg_ta if lang == "ta" else msg_en
        if wants_json:
            return JsonResponse({"ok": False, "error": msg}, status=status)
        messages.error(request, msg)
        return redirect("login")

    client_id = (getattr(settings, "GOOGLE_CLIENT_ID", "") or "").strip()
    if not client_id:
        return _fail(
            "Google Sign-In is not enabled yet. Please sign in with email.",
            "Google உள்நுழைவு இன்னும் இயக்கப்படவில்லை. மின்னஞ்சல் மூலம் உள்நுழையவும்.",
            status=503,
        )

    if not allow_rate(request, "google_auth"):
        return _fail(
            "Too many sign-in attempts. Please wait a few minutes and try again.",
            "அதிக முயற்சிகள் நடந்துள்ளன. சில நிமிடங்கள் கழித்து மீண்டும் முயற்சிக்கவும்.",
            status=429,
        )

    credential = ""
    next_url = ""
    if (request.content_type or "").startswith("application/json"):
        try:
            body = json.loads(request.body.decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError):
            return _fail("Invalid sign-in request.", "தவறான உள்நுழைவு கோரிக்கை.")
        if not isinstance(body, dict):
            return _fail("Invalid sign-in request.", "தவறான உள்நுழைவு கோரிக்கை.")
        credential = (body.get("credential") or "").strip()
        next_url = (body.get("next") or "").strip()
    else:
        credential = (request.POST.get("credential") or "").strip()
        next_url = (request.POST.get("next") or "").strip()

    try:
        profile = verify_google_id_token(credential, client_id)
    except GoogleAuthError:
        return _fail(
            "Could not verify your Google sign-in. Please try again or use email login.",
            "Google உள்நுழைவைச் சரிபார்க்க முடியவில்லை. மீண்டும் முயற்சிக்கவும் அல்லது மின்னஞ்சல் மூலம் உள்நுழையவும்.",
        )

    user, created = _get_or_create_google_user(profile)
    if not created:
        if not user.is_active:
            return _fail(
                "This account is inactive.",
                "இந்தக் கணக்கு செயலில் இல்லை.",
                status=403,
            )
        if user.is_staff or user.is_superuser:
            return _fail(
                "Staff accounts must sign in with email and password.",
                "நிர்வாகக் கணக்குகள் மின்னஞ்சல் மற்றும் கடவுச்சொல் மூலம் உள்நுழைய வேண்டும்.",
                status=403,
            )
        if not user.first_name and profile["name"]:
            user.first_name = profile["name"]
            user.save(update_fields=["first_name"])

    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    target = _safe_redirect(request, next_url, lang=lang)
    if wants_json:
        return JsonResponse({"ok": True, "redirect": target})
    return redirect(target)
