from django.utils import translation

LANG_COOKIE = "tn_lang"
LANGS = ("en", "ta")


def current_lang(request):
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
            return self.get_response(request)
        finally:
            translation.deactivate()
