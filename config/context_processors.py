from django.conf import settings

from pages.language import current_lang


def site(request):
    client = (settings.ADSENSE_CLIENT or "").strip()
    show_real_ads = bool(client) and not settings.DEBUG
    return {
        "ui_lang": current_lang(request),
        "adsense_client": client,
        "adsense_slots": {
            "header": settings.ADSENSE_SLOT_HEADER,
            "feed": settings.ADSENSE_SLOT_FEED,
            "detail": settings.ADSENSE_SLOT_DETAIL,
            "sidebar": settings.ADSENSE_SLOT_SIDEBAR,
            "footer": settings.ADSENSE_SLOT_FOOTER,
        },
        "show_real_ads": show_real_ads,
        "canonical_url": request.build_absolute_uri(request.path),
        "site_origin": f"{request.scheme}://{request.get_host()}",
    }
