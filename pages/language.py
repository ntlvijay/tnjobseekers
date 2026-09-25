LANG_COOKIE = "tn_lang"
LANGS = ("en", "ta")


def current_lang(request):
    lang = request.COOKIES.get(LANG_COOKIE, "en")
    return lang if lang in LANGS else "en"


def safe_next(raw):
    if raw and raw.startswith("/") and not raw.startswith("//"):
        return raw
    return "/"
