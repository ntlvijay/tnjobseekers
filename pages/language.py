from urllib.parse import urlsplit

from django.utils import translation
from django.utils.http import url_has_allowed_host_and_scheme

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


def safe_next(raw, request=None):
    """Allow only a local path. Reject protocol-relative, control-char, and backslash tricks."""
    if not isinstance(raw, str):
        return "/"
    url = raw.strip()
    if (
        not url.startswith("/")
        or url.startswith("//")
        or "\\" in url
        or any(ord(ch) < 32 or ord(ch) == 127 for ch in url)
    ):
        return "/"
    parsed = urlsplit(url)
    if parsed.scheme or parsed.netloc:
        return "/"
    allowed_hosts = {request.get_host()} if request is not None else None
    if not url_has_allowed_host_and_scheme(url, allowed_hosts=allowed_hosts, require_https=False):
        return "/"
    return url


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
                secure=request.is_secure(),
                path="/",
            )
        return response
