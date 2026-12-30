"""Micro-cache for active BlockedPhrase rules with instant signal invalidation."""

from __future__ import annotations

import logging

from django.core.cache import cache
from django.db import DatabaseError

logger = logging.getLogger(__name__)

ACTIVE_PHRASES_CACHE_KEY = "vp:blocked_phrases:v1"
ACTIVE_PHRASES_TTL = 300


def invalidate_blocked_phrases_cache(*_args, **_kwargs) -> None:
    cache.delete(ACTIVE_PHRASES_CACHE_KEY)


def get_active_blocked_phrases(*, fail_open: bool = False) -> tuple[tuple[str, str], ...]:
    """Return cached ``((phrase, severity), ...)`` for active BlockedPhrase rows.

    Never caches an empty fallback when a ``DatabaseError`` occurs.
    """
    cached = cache.get(ACTIVE_PHRASES_CACHE_KEY)
    if cached is not None:
        return cached

    from moderation.models import BlockedPhrase

    try:
        rows = tuple(
            BlockedPhrase.objects.filter(is_active=True).values_list("phrase", "severity")
        )
    except DatabaseError:
        if fail_open:
            logger.warning("moderation.cache: database unavailable for BlockedPhrase lookup")
            return ()
        raise

    cache.set(ACTIVE_PHRASES_CACHE_KEY, rows, ACTIVE_PHRASES_TTL)
    return rows
