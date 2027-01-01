"""Cache-backed request limits. LocMem is per-process; Redis (REDIS_URL) is shared across workers."""

from django.core.cache import cache

# action: (max hits, window seconds)
LIMITS = {
    "register": (5, 3600),
    "post": (8, 3600),
    "comment": (20, 600),
    "poll": (30, 60),
    "feedback": (5, 3600),
    "login": (20, 900),
    "reset": (8, 3600),
    "admin_login": (10, 900),
    "react": (40, 60),
    "report": (12, 3600),
    "typing": (30, 60),
    "scam": (20, 600),
    "story": (5, 3600),
    "story_comment": (20, 600),
    "story_react": (40, 60),
    "google_auth": (20, 600),
    "profile_edit": (15, 3600),
    "dm_request": (5, 86400),
    "dm_send": (30, 600),
    "dm_poll": (30, 60),
    "dm_block": (20, 3600),
}


def client_ip(request):
    parts = [part.strip() for part in (request.META.get("HTTP_X_FORWARDED_FOR") or "").split(",") if part.strip()]
    if parts:
        # Rightmost entry is appended by the edge proxy; leftmost entries are client-spoofable.
        return parts[-1][:64]
    return (request.META.get("REMOTE_ADDR") or "0.0.0.0")[:64]


def _identity(request, action):
    if action in {
        "post",
        "comment",
        "react",
        "typing",
        "report",
        "story",
        "story_comment",
        "story_react",
        "profile_edit",
        "dm_request",
        "dm_send",
        "dm_poll",
        "dm_block",
    } and getattr(request.user, "is_authenticated", False):
        return f"{action}:u{request.user.pk}"
    return f"{action}:ip{client_ip(request)}"


def allow_rate(request, action):
    """Record one hit. Return False when the caller should stop."""
    limit, window = LIMITS[action]
    key = f"rl:{_identity(request, action)}"
    if cache.add(key, 1, window):
        return True
    try:
        count = cache.incr(key)
    except ValueError:
        cache.set(key, 1, window)
        return True
    return count <= limit


class AdminLoginRateMiddleware:
    """Throttle POST /admin/login/ so staff guessing is not unlimited."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path.rstrip("/") or "/"
        if request.method == "POST" and path == "/admin/login":
            if not allow_rate(request, "admin_login"):
                from django.http import HttpResponse

                response = HttpResponse(
                    "Too many attempts. Wait a minute and try again.\n",
                    status=429,
                    content_type="text/plain; charset=utf-8",
                )
                response["Retry-After"] = "60"
                response["Cache-Control"] = "no-store"
                response["X-Robots-Tag"] = "noindex, nofollow"
                return response
        return self.get_response(request)
