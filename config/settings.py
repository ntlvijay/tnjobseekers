"""Settings for tnjobseekers — a small independent Tamil Nadu job guide."""
import logging
import mimetypes
from pathlib import Path

import environ
from django.core.exceptions import ImproperlyConfigured

mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("image/svg+xml", ".svg")
mimetypes.add_type("application/manifest+json", ".webmanifest")

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, True),
    ALLOWED_HOSTS=(list, ["localhost", "127.0.0.1"]),
    CSRF_TRUSTED_ORIGINS=(list, []),
    SECURE_SSL_REDIRECT=(bool, False),
)
environ.Env.read_env(BASE_DIR / ".env")

SECRET_KEY = env(
    "SECRET_KEY",
    default="django-insecure-dev-only-change-me-before-any-public-host",
)
DEBUG = env("DEBUG")

# Always accept the live hosts so a custom domain works even if Render env is stale.
PUBLIC_HOSTS = (
    "tnjobseekers.onrender.com",
    "velaipechu.com",
    "www.velaipechu.com",
)


def _unique_extend(current, extra):
    seen = set(current)
    out = list(current)
    for item in extra:
        if item and item not in seen:
            seen.add(item)
            out.append(item)
    return out


ALLOWED_HOSTS = _unique_extend(env("ALLOWED_HOSTS"), PUBLIC_HOSTS)
CSRF_TRUSTED_ORIGINS = _unique_extend(
    env("CSRF_TRUSTED_ORIGINS"),
    [f"https://{host}" for host in PUBLIC_HOSTS],
)

if not DEBUG and (
    SECRET_KEY.startswith("django-insecure")
    or SECRET_KEY in {"change-me", "change-me-to-a-long-random-string"}
    or len(SECRET_KEY) < 50
):
    raise ImproperlyConfigured(
        "Set a long random SECRET_KEY before running with DEBUG=False."
    )

# Production, behind HTTPS:
#   DEBUG=False
#   ALLOWED_HOSTS and CSRF_TRUSTED_ORIGINS already include velaipechu.com
#   SECURE_SSL_REDIRECT=True
SECURE_SSL_REDIRECT = env("SECURE_SSL_REDIRECT")
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"
# Required for Google Identity Services ("Continue with Google" popup) in both dev and production.
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin-allow-popups"
PERMISSIONS_POLICY = "camera=(), microphone=(), geolocation=(), payment=(), usb=()"
_DEFAULT_CSP_REPORT_ONLY = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' https://accounts.google.com "
    "https://static.cloudflareinsights.com "
    "https://pagead2.googlesyndication.com https://partner.googleadservices.com "
    "https://tpc.googlesyndication.com https://*.adtrafficquality.google; "
    "style-src 'self' 'unsafe-inline' https://accounts.google.com; "
    "img-src 'self' data: https:; "
    "font-src 'self'; "
    "connect-src 'self' https://accounts.google.com https://cloudflareinsights.com "
    "https://pagead2.googlesyndication.com "
    "https://*.adtrafficquality.google https://*.google.com; "
    "frame-src https://accounts.google.com https://googleads.g.doubleclick.net "
    "https://tpc.googlesyndication.com https://www.google.com; "
    "worker-src 'self'; "
    "base-uri 'self'; object-src 'none'; frame-ancestors 'none'; form-action 'self'"
)
CSP_REPORT_ONLY = env(
    "CSP_REPORT_ONLY",
    default=_DEFAULT_CSP_REPORT_ONLY if not DEBUG else "",
).strip()
if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "listings",
    "pages",
    "moderation",
    "seekers",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "pages.cache_utils.SecurityHeadersMiddleware",
    "django.middleware.gzip.GZipMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "pages.language.UiLanguageMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "moderation.ratelimit.AdminLoginRateMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "config.context_processors.site",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# v1: SQLite file. Set DATABASE_URL to a Postgres URL when you move off SQLite.
DATABASES = {
    "default": env.db(
        "DATABASE_URL",
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
    )
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "config.storage.HashedStaticStorage",
    },
}
WHITENOISE_MAX_AGE = 0 if DEBUG else 31536000
WHITENOISE_MIMETYPES = {
    ".webmanifest": "application/manifest+json",
}

REDIS_URL = env("REDIS_URL", default="")
if REDIS_URL:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": REDIS_URL,
            "TIMEOUT": 300,
        }
    }
    SESSION_ENGINE = "django.contrib.sessions.backends.cached_db"
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "tnjobseekers",
            "TIMEOUT": 300,
            "OPTIONS": {
                "MAX_ENTRIES": 3000,
            },
        }
    }
    if not DEBUG:
        logging.getLogger(__name__).warning(
            "REDIS_URL is unset. Rate limits and cache stay per-process and will not hold 1,000 concurrent users."
        )

def _configure_postgres_pooler(
    db_cfg,
    conn_max_age_override=None,
    connect_timeout=10,
):
    db_host = str(db_cfg.get("HOST") or "")
    db_port = str(db_cfg.get("PORT") or "")
    is_pooler = "-pooler." in db_host or ".pooler." in db_host or db_port == "6543"
    default_conn_max_age = 0 if is_pooler else 60
    db_cfg["CONN_MAX_AGE"] = (
        conn_max_age_override if conn_max_age_override is not None else default_conn_max_age
    )
    db_cfg["CONN_HEALTH_CHECKS"] = True
    if is_pooler:
        db_cfg["DISABLE_SERVER_SIDE_CURSORS"] = True
    opts = db_cfg.setdefault("OPTIONS", {})
    opts.setdefault("connect_timeout", connect_timeout)
    opts.setdefault("application_name", "velaipechu")
    if db_host and db_host not in {"localhost", "127.0.0.1"}:
        opts.setdefault("sslmode", "require")
        opts.setdefault("keepalives", 1)
        opts.setdefault("keepalives_idle", 30)
        opts.setdefault("keepalives_interval", 10)
        opts.setdefault("keepalives_count", 3)


if "postgresql" in DATABASES["default"]["ENGINE"]:
    _raw_conn_max_age = env.str("CONN_MAX_AGE", default="").strip()
    _conn_max_age_override = int(_raw_conn_max_age) if _raw_conn_max_age else None
    _connect_timeout = env.int("DB_CONNECT_TIMEOUT", default=10)
    _configure_postgres_pooler(
        DATABASES["default"],
        _conn_max_age_override,
        connect_timeout=_connect_timeout,
    )
elif "sqlite3" in DATABASES["default"]["ENGINE"]:
    DATABASES["default"].setdefault("OPTIONS", {}).setdefault("timeout", 20)

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
DATA_UPLOAD_MAX_MEMORY_SIZE = 524288
FILE_UPLOAD_MAX_MEMORY_SIZE = 524288

ADSENSE_CLIENT = env("ADSENSE_CLIENT", default="")
ADSENSE_SLOT_HEADER = env("ADSENSE_SLOT_HEADER", default="")
ADSENSE_SLOT_FEED = env("ADSENSE_SLOT_FEED", default="")
ADSENSE_SLOT_DETAIL = env("ADSENSE_SLOT_DETAIL", default="")
ADSENSE_SLOT_SIDEBAR = env("ADSENSE_SLOT_SIDEBAR", default="")
ADSENSE_SLOT_FOOTER = env("ADSENSE_SLOT_FOOTER", default="")
CLOUDFLARE_ANALYTICS_TOKEN = env("CLOUDFLARE_ANALYTICS_TOKEN", default="").strip()
WHATSAPP_CHANNEL_URL = env("WHATSAPP_CHANNEL_URL", default="").strip()
GOOGLE_CLIENT_ID = env("GOOGLE_CLIENT_ID", default="").strip()
GOOGLE_SITE_VERIFICATION = env("GOOGLE_SITE_VERIFICATION", default="")
GOOGLE_SITE_VERIFICATION_FILE = (
    env("GOOGLE_SITE_VERIFICATION_FILE", default="googlef8534865187a46b4.html").strip()
    or "googlef8534865187a46b4.html"
)

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "seekers:list"
LOGOUT_REDIRECT_URL = "home"

BREVO_API_KEY = env("BREVO_API_KEY", default="").strip()
RESEND_API_KEY = env("RESEND_API_KEY", default="").strip()
EMAIL_TIMEOUT = env.int("EMAIL_TIMEOUT", default=8)
_EXPLICIT_EMAIL_BACKEND = env("EMAIL_BACKEND", default="").strip()
if _EXPLICIT_EMAIL_BACKEND:
    EMAIL_BACKEND = _EXPLICIT_EMAIL_BACKEND
elif BREVO_API_KEY:
    EMAIL_BACKEND = "config.email_backends.BrevoAPIEmailBackend"
elif RESEND_API_KEY:
    EMAIL_BACKEND = "config.email_backends.ResendAPIEmailBackend"
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
EMAIL_HOST = env("EMAIL_HOST", default="")
EMAIL_PORT = env.int("EMAIL_PORT", default=587)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=True)
DEFAULT_FROM_EMAIL = (
    env("DEFAULT_FROM_EMAIL", default="VelaiPechu <noreply@velaipechu.com>").strip()
    or "VelaiPechu <noreply@velaipechu.com>"
)
if not DEBUG and "console.EmailBackend" in EMAIL_BACKEND:
    logging.getLogger(__name__).warning(
        "DEBUG=False still has no email provider. Set BREVO_API_KEY or RESEND_API_KEY for HTTPS delivery on Render Free."
    )
    EMAIL_BACKEND = "django.core.mail.backends.dummy.EmailBackend"


def _is_email_configured(backend: str, brevo_key: str, resend_key: str, email_host: str) -> bool:
    if not backend or "dummy.EmailBackend" in backend:
        return False
    if "BrevoAPIEmailBackend" in backend:
        return bool(brevo_key)
    if "ResendAPIEmailBackend" in backend:
        return bool(resend_key)
    if "smtp.EmailBackend" in backend:
        return bool(email_host)
    return True


EMAIL_RESET_CONFIGURED = _is_email_configured(
    EMAIL_BACKEND,
    BREVO_API_KEY,
    RESEND_API_KEY,
    EMAIL_HOST,
)
