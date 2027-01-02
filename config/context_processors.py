from django.conf import settings
from django.core.cache import cache

from pages.language import current_lang, safe_next
from pages.seo import (
    canonical_url,
    dumps_ld,
    hreflang_links,
    origin,
    robots_for_request,
    switch_urls,
    website_graph,
)
from seekers.dm_views import dm_unread_count_for


def show_ad_slots(request):
    """Skip ads on thin, legal, and account pages so they stay readable and policy-safe."""
    if getattr(request, "resolver_match", None) is None:
        return False
    path = request.path
    if (
        path.startswith("/accounts/")
        or path.startswith("/admin/")
        or path.startswith("/health/")
        or path.startswith("/ping/")
        or path.startswith("/messages/")
        or path.startswith("/members/")
        or path in {"/offline/", "/sw.js"}
    ):
        return False
    if path in {"/disclaimer/", "/privacy/", "/requests/new/", "/layoff/stories/new/"}:
        return False
    if path.endswith("/report/") or path.endswith("/edit/") or path.endswith("/delete/"):
        return False
    return True


def site(request):
    client = (settings.ADSENSE_CLIENT or "").strip()
    slots_ok = show_ad_slots(request)
    show_real_ads = bool(client) and not settings.DEBUG and slots_ok
    lang = current_lang(request)
    langs = switch_urls(request)
    google_client_id = (getattr(settings, "GOOGLE_CLIENT_ID", "") or "").strip()
    user = getattr(request, "user", None)
    path = request.path
    show_google_one_tap = (
        bool(google_client_id)
        and not (user and user.is_authenticated)
        and (
            path == "/"
            or path.startswith(("/requests/", "/layoff/stories/", "/accounts/login/", "/accounts/register/"))
        )
    )
    load_google_auth = (
        bool(google_client_id)
        and not (user and user.is_authenticated)
        and (show_google_one_tap or path.startswith("/accounts/"))
    )
    raw_next = (request.GET.get("next") or "").strip()
    google_next_url = ""
    if raw_next:
        candidate = safe_next(raw_next, request)
        if candidate != "/" and not candidate.startswith(("/accounts/", "/admin/")):
            google_next_url = candidate
    if not google_next_url and not path.startswith(("/accounts/", "/admin/")):
        google_next_url = safe_next(request.get_full_path(), request)
    site_origin = origin(request)
    site_ld_key = f"vp:site_ld:{site_origin}:{lang}"
    site_ld = cache.get(site_ld_key)
    if site_ld is None:
        site_ld = dumps_ld(website_graph(request))
        cache.set(site_ld_key, site_ld, 3600)
    return {
        "ui_lang": lang,
        "google_client_id": google_client_id,
        "show_google_one_tap": show_google_one_tap,
        "load_google_auth": load_google_auth,
        "google_next_url": google_next_url,
        "email_reset_configured": getattr(settings, "EMAIL_RESET_CONFIGURED", True),
        "cloudflare_analytics_token": (getattr(settings, "CLOUDFLARE_ANALYTICS_TOKEN", "") or "").strip(),
        "whatsapp_channel_url": (getattr(settings, "WHATSAPP_CHANNEL_URL", "") or "").strip(),
        "adsense_client": client,
        "adsense_slots": {
            "header": settings.ADSENSE_SLOT_HEADER,
            "feed": settings.ADSENSE_SLOT_FEED,
            "detail": settings.ADSENSE_SLOT_DETAIL,
            "sidebar": settings.ADSENSE_SLOT_SIDEBAR,
            "footer": settings.ADSENSE_SLOT_FOOTER,
        },
        "show_ad_slots": slots_ok,
        "show_real_ads": show_real_ads,
        "google_site_verification": (settings.GOOGLE_SITE_VERIFICATION or "").strip(),
        "canonical_url": canonical_url(request),
        "site_origin": site_origin,
        "hreflang_links": hreflang_links(request),
        "lang_en_url": langs["en"],
        "lang_ta_url": langs["ta"],
        "robots_content": robots_for_request(request),
        "og_image_url": request.build_absolute_uri("/static/og-cover.jpg"),
        "og_locale": "ta_IN" if lang == "ta" else "en_IN",
        "og_locale_alt": "en_IN" if lang == "ta" else "ta_IN",
        "site_ld": site_ld,
        "feed_url": request.build_absolute_uri("/feed.xml"),
        "dm_unread_count": dm_unread_count_for(user),
    }
