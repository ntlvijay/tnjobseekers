"""Shared backend caching, DB circuit breaker, and conditional ETag helpers."""

from __future__ import annotations

import hashlib
import logging
import math

from django.conf import settings
from django.core.cache import cache
from django.db import DatabaseError
from django.http import HttpResponseNotModified

logger = logging.getLogger(__name__)

PERMISSIONS_POLICY_DEFAULT = (
    "camera=(), microphone=(), geolocation=(), payment=(), usb=()"
)


class SecurityHeadersMiddleware:
    """Attach safe Permissions-Policy and optional CSP-Report-Only headers on responses."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        policy = getattr(settings, "PERMISSIONS_POLICY", PERMISSIONS_POLICY_DEFAULT)
        if policy and "Permissions-Policy" not in response:
            response["Permissions-Policy"] = policy
        csp_ro = getattr(settings, "CSP_REPORT_ONLY", "")
        if csp_ro and "Content-Security-Policy-Report-Only" not in response:
            response["Content-Security-Policy-Report-Only"] = csp_ro
        return response

DB_CIRCUIT_BREAKER_KEY = "vp:db_down"
DB_CIRCUIT_BREAKER_TTL = 30
PAGE_MICROCACHE_TTL = 60
STALE_LKG_TTL = 1800


def db_circuit_open() -> bool:
    return bool(cache.get(DB_CIRCUIT_BREAKER_KEY))


def trip_db_circuit(ttl: int = DB_CIRCUIT_BREAKER_TTL) -> None:
    cache.set(DB_CIRCUIT_BREAKER_KEY, True, ttl)


def clear_db_circuit() -> None:
    cache.delete(DB_CIRCUIT_BREAKER_KEY)


def bump_cache_version(key: str) -> None:
    try:
        cache.incr(key)
    except ValueError:
        cache.set(key, 2, None)


def jr_cache_ver() -> str:
    versions = cache.get_many(("vp:jr_ver", "vp:sitemap_ver"))
    return f"{versions.get('vp:jr_ver', 1)}:{versions.get('vp:sitemap_ver', 1)}"


def story_cache_ver() -> str:
    versions = cache.get_many(("vp:story_ver", "vp:sitemap_ver"))
    return f"{versions.get('vp:story_ver', 1)}:{versions.get('vp:sitemap_ver', 1)}"


class CachedPaginator:
    """Lightweight in-memory paginator backed by an integer count (zero QuerySets)."""

    def __init__(self, count: int, per_page: int):
        self.count = max(0, int(count))
        self.per_page = max(1, int(per_page))
        self.num_pages = max(1, math.ceil(self.count / self.per_page)) if self.count else 1


class CachedPage:
    """Django Page-compatible wrapper over an already-evaluated list + count tuple."""

    def __init__(self, items: list, *, per_page: int, count: int, number: int = 1):
        self.object_list = list(items)
        self.number = number
        self.paginator = CachedPaginator(count, per_page)

    def __iter__(self):
        return iter(self.object_list)

    def __len__(self):
        return len(self.object_list)

    def __bool__(self):
        return bool(self.object_list)

    def __getitem__(self, index):
        return self.object_list[index]

    def has_previous(self) -> bool:
        return self.number > 1

    def has_next(self) -> bool:
        return self.number < self.paginator.num_pages

    def previous_page_number(self) -> int:
        return max(1, self.number - 1)

    def next_page_number(self) -> int:
        return min(self.paginator.num_pages, self.number + 1)


def cached_first_page(
    cache_key: str,
    queryset_factory,
    *,
    per_page: int,
    ttl: int = PAGE_MICROCACHE_TTL,
    stale_ttl: int = STALE_LKG_TTL,
    label: str = "page1",
) -> CachedPage:
    """Micro-cache page 1 as a pickle-safe (list, total_count) tuple with zero QuerySets."""

    def _load():
        qs = queryset_factory()
        items = list(qs[:per_page])
        total = qs.count() if len(items) == per_page else len(items)
        return (items, total)

    items, total = cached_db_read(
        cache_key,
        _load,
        lambda: ([], 0),
        ttl=ttl,
        stale_ttl=stale_ttl,
        label=label,
    )
    return CachedPage(items, per_page=per_page, count=total, number=1)


def cached_db_read(
    cache_key: str,
    loader,
    fallback,
    *,
    ttl: int = PAGE_MICROCACHE_TTL,
    stale_ttl: int = STALE_LKG_TTL,
    label: str = "view",
):
    """Micro-cache a DB read with stale-while-error LKG fallback; never cache error fallbacks."""
    cached = cache.get(cache_key)
    if cached is not None:
        return cached
    lkg_key = f"vp:lkg:{cache_key}"
    if db_circuit_open():
        lkg = cache.get(lkg_key) if stale_ttl > 0 else None
        if lkg is not None:
            return lkg
        return fallback() if callable(fallback) else fallback
    try:
        value = loader()
    except DatabaseError:
        trip_db_circuit()
        logger.warning("%s: database unavailable", label)
        lkg = cache.get(lkg_key) if stale_ttl > 0 else None
        if lkg is not None:
            return lkg
        return fallback() if callable(fallback) else fallback
    cache.set(cache_key, value, ttl)
    if stale_ttl > 0:
        cache.set(lkg_key, value, stale_ttl)
    return value


def _etag_matches(if_none_match: str, etag: str) -> bool:
    if not if_none_match:
        return False
    target = etag.removeprefix("W/").strip()
    for raw in if_none_match.split(","):
        token = raw.strip()
        if token == "*":
            return True
        if token.removeprefix("W/").strip() == target:
            return True
    return False


def apply_conditional_etag(request, response, *, cache_control: str | None = None):
    """Attach a weak blake2b ETag and return 304 Not Modified when If-None-Match matches."""
    if cache_control and "Cache-Control" not in response:
        response["Cache-Control"] = cache_control
    if (
        request.method not in {"GET", "HEAD"}
        or response.status_code != 200
        or getattr(response, "streaming", False)
        or response.cookies
    ):
        return response
    etag = f'W/"{hashlib.blake2b(response.content, digest_size=8).hexdigest()}"'
    response["ETag"] = etag
    # Skip 304 on explicit ?lang= switches so UiLanguageMiddleware still sends a full 200 + Set-Cookie.
    if request.GET.get("lang"):
        return response
    if _etag_matches(request.headers.get("If-None-Match", ""), etag):
        not_modified = HttpResponseNotModified()
        not_modified["ETag"] = etag
        for header in ("Cache-Control", "Vary", "X-Robots-Tag"):
            if header in response:
                not_modified[header] = response[header]
        return not_modified
    return response
