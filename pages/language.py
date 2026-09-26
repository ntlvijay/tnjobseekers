from django.utils import translation

LANG_COOKIE = "tn_lang"
LANGS = ("en", "ta")


def query_lang(request):
    lang = (request.GET.get("lang") or "").strip().lower()
    return lang if lang in LANGS else ""


def current_lang(request):
    explicit = query_lang(request)
    if explicit:
        return explicit
    lang = request.COOKIES.get(LANG_COOKIE, "en")
    return lang if lang in LANGS else "en"


def phrase(en, ta):
    return ta if translation.get_language() == "ta" else en


def safe_next(raw):
    if raw and raw.startswith("/") and not raw.startswith("//"):
        return raw
    return "/"


class UiLanguageMiddleware:
    """Match Django's language to the site cookie so dates and form errors follow the page."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        lang = current_lang(request)
        translation.activate(lang)
        request.LANGUAGE_CODE = lang
        try:
            response = self.get_response(request)
        finally:
            translation.deactivate()
        chosen = query_lang(request)
        if chosen:
            response.set_cookie(
                LANG_COOKIE,
                chosen,
                max_age=60 * 60 * 24 * 365,
                samesite="Lax",
                path="/",
            )
        return response
