"""Hosts that must never be stored as a company career link."""
from urllib.parse import urlparse

# Entire hosts. Subdomains are included.
DENY_HOSTS = frozenset(
    {
        "wa.me",
        "whatsapp.com",
        "api.whatsapp.com",
        "t.me",
        "telegram.me",
        "telegram.org",
        "bit.ly",
        "tinyurl.com",
        "goog.le",
    }
)


def _bare_host(hostname: str) -> str:
    host = (hostname or "").lower().rstrip(".")
    if host.startswith("www."):
        host = host[4:]
    return host


def host_is_denied(hostname: str, path: str = "") -> bool:
    host = _bare_host(hostname)
    if not host:
        return True
    for denied in DENY_HOSTS:
        if host == denied or host.endswith("." + denied):
            return True
    if host == "maps.google.com" or host.endswith(".maps.google.com"):
        return True
    # google.com itself: only Maps and Jobs paths, not every Google URL.
    if host == "google.com":
        p = "/" + (path or "").lower().lstrip("/")
        if p.startswith("/maps") or p.startswith("/jobs"):
            return True
    return False


def validate_company_url(url: str) -> str:
    """Return a normalised https URL or raise ValueError."""
    raw = (url or "").strip()
    parsed = urlparse(raw)
    if parsed.scheme.lower() != "https" or not parsed.hostname:
        raise ValueError("Company link must start with https://.")
    if host_is_denied(parsed.hostname, parsed.path):
        raise ValueError(
            "This link host is not allowed. Messaging shortcuts, URL shorteners, "
            "and Google Maps or Google Jobs paths cannot be published."
        )
    rest = raw.split("://", 1)[1]
    return "https://" + rest
