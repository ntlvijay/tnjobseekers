"""Canonical URLs, hreflang, and JSON-LD for English + Tamil pages."""

from __future__ import annotations

import json
import logging
from urllib.parse import urlencode

from listings.choices import Category, District
from pages.language import current_lang


SITE_NAME = "வேலைPechu"
SITE_NAME_EN = "Velaipechu"
INDEX_DIRECTIVE = "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1"
NOINDEX_DIRECTIVE = "noindex, follow"
CANONICAL_KEYS = ("district", "category", "situation", "page", "q")


def origin(request):
    return f"{request.scheme}://{request.get_host()}"


def choice_label(label, lang):
    text = str(label)
    if " / " not in text:
        return text
    english, tamil = text.split(" / ", 1)
    return tamil if lang == "ta" else english


def title_with_place(title, place, *aliases):
    """Append a district only when the title does not already name that place."""
    base = (title or "").strip()
    loc = (place or "").strip()
    haystack = base.casefold()
    for name in (loc, *aliases):
        token = (name or "").strip()
        if token and token.casefold() in haystack:
            return base
    if loc:
        return f"{base} in {loc}"
    return base


def localize_path(path, lang):
    if not path:
        path = "/"
    if lang != "ta":
        return path
    if "lang=" in path:
        return path
    joiner = "&" if "?" in path else "?"
    return f"{path}{joiner}lang=ta"


def _query_pairs(request, lang):
    pairs = []
    for key in CANONICAL_KEYS:
        value = request.GET.get(key, "")
        if not value:
            continue
        if key == "page" and value in {"", "1"}:
            continue
        pairs.append((key, value))
    if lang == "ta":
        pairs.append(("lang", "ta"))
    return pairs


def absolute_page(request, lang):
    query = urlencode(_query_pairs(request, lang))
    return request.build_absolute_uri(request.path) + (f"?{query}" if query else "")


def language_urls(request):
    return {
        "en": absolute_page(request, "en"),
        "ta": absolute_page(request, "ta"),
    }


def switch_urls(request):
    """Force a language even if the tn_lang cookie points the other way."""
    english = absolute_page(request, "en")
    joiner = "&" if "?" in english else "?"
    return {
        "en": f"{english}{joiner}lang=en",
        "ta": absolute_page(request, "ta"),
    }


def canonical_url(request):
    return absolute_page(request, current_lang(request))


def hreflang_links(request):
    urls = language_urls(request)
    return [
        {"lang": "en-IN", "href": urls["en"]},
        {"lang": "ta-IN", "href": urls["ta"]},
        {"lang": "x-default", "href": urls["en"]},
    ]


def robots_for_request(request):
    path = request.path
    if path.endswith("/thread/") or path.endswith("/typing/") or path.endswith("/report/") or path.endswith("/react/") or "/comments/" in path:
        return NOINDEX_DIRECTIVE
    if path.startswith("/accounts/") or path.startswith("/admin/") or path.startswith("/health/"):
        return NOINDEX_DIRECTIVE
    if path in {"/requests/new/", "/layoff/stories/new/", "/lang/"} or path.endswith("/edit/") or path.endswith("/delete/"):
        return NOINDEX_DIRECTIVE
    posted = request.GET.get("posted")
    district = request.GET.get("district")
    category = request.GET.get("category")
    situation = request.GET.get("situation")
    stage = request.GET.get("stage")
    sector = request.GET.get("sector")
    query = (request.GET.get("q") or "").strip()
    active_facets = sum(1 for val in (district, category, situation, stage, sector) if val)
    if posted or query or active_facets > 1:
        return NOINDEX_DIRECTIVE
    if path == "/layoff/stories/" and active_facets >= 1:
        return NOINDEX_DIRECTIVE
    return INDEX_DIRECTIVE


def dumps_ld(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def website_graph(request):
    home = f"{origin(request)}/"
    logo = request.build_absolute_uri("/static/logo.png")
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE_NAME,
        "alternateName": [SITE_NAME_EN, "வேலைப்பேச்சு", "TN Job Search", "TN வேலை"],
        "url": home,
        "inLanguage": ["en", "ta"],
        "description": "Public job requests and discussion for people looking for work in Tamil Nadu. Not a placement agency.",
        "potentialAction": {
            "@type": "SearchAction",
            "target": f"{origin(request)}/requests/?q={{search_term_string}}",
            "query-input": "required name=search_term_string",
        },
        "publisher": {
            "@type": "Organization",
            "name": SITE_NAME,
            "alternateName": SITE_NAME_EN,
            "url": home,
            "logo": {"@type": "ImageObject", "url": logo},
            "areaServed": {"@type": "AdministrativeArea", "name": "Tamil Nadu, India"},
        },
    }


def faq_ld(pairs):
    """Build FAQPage schema from (question, answer) pairs matching visible page copy."""
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in pairs
        ],
    }


def tool_ld(request, name, description, category="UtilitiesApplication"):
    """Build WebApplication schema for free calculators and checkers."""
    return {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": name,
        "description": description,
        "url": request.build_absolute_uri(request.path),
        "applicationCategory": category,
        "operatingSystem": "Any",
        "isAccessibleForFree": True,
        "inLanguage": ["en", "ta"],
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"},
    }


def breadcrumb_ld(request, crumbs):
    items = []
    for index, crumb in enumerate(crumbs, start=1):
        items.append(
            {
                "@type": "ListItem",
                "position": index,
                "name": crumb["name"],
                "item": crumb["url"],
            }
        )
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def discussion_ld(request, post, comment_count=0):
    text = " ".join(post.public_description.split())
    url = request.build_absolute_uri(post.get_absolute_url())
    return {
        "@context": "https://schema.org",
        "@type": "DiscussionForumPosting",
        "headline": post.public_title,
        "text": text,
        "url": url,
        "mainEntityOfPage": url,
        "datePublished": post.created_at.isoformat(),
        "dateModified": post.updated_at.isoformat(),
        "author": {"@type": "Person", "name": post.author_name},
        "about": {
            "@type": "Place",
            "name": f"{choice_label(post.get_district_display(), 'en')}, Tamil Nadu",
        },
        "commentCount": comment_count,
        "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": f"{origin(request)}/"},
        "inLanguage": ["en", "ta"],
    }


def sitemap_pairs(request):
    """Yield dicts with loc, lastmod, and hreflang cluster for each indexable URL."""
    from django.urls import reverse
    from seekers.models import JobRequest, LayoffStory

    static_names = [
        "home",
        "pages:ctc",
        "pages:resume",
        "pages:district-index",
        "pages:layoff-hub",
        "pages:layoff-news-index",
        "pages:layoff-tracker",
        "stories:list",
        "pages:layoff-settlement",
        "pages:layoff-pf-calc",
        "pages:layoff-notice-buyout",
        "pages:layoff-scam-check",
        "pages:layoff-decoder",
        "pages:about",
        "pages:disclaimer",
        "pages:privacy",
        "pages:guide-index",
        "seekers:list",
        "feed-page",
    ]
    rows = []
    for name in static_names:
        path = reverse(name)
        rows.append((request.build_absolute_uri(path), ""))
    from pages.districts_data import DISTRICT_LASTMOD
    from pages.guides import GUIDES
    from pages.layoff_data import LAYOFF_GUIDES
    from pages.layoff_news_data import LAYOFF_NEWS

    for value, _label in District.choices:
        path = reverse("pages:district-detail", kwargs={"district": value})
        rows.append((request.build_absolute_uri(path), DISTRICT_LASTMOD))
    for guide in GUIDES:
        path = reverse("pages:guide-detail", kwargs={"slug": guide["slug"]})
        rows.append((request.build_absolute_uri(path), DISTRICT_LASTMOD))
    for guide in LAYOFF_GUIDES:
        path = reverse("pages:layoff-guide-detail", kwargs={"slug": guide["slug"]})
        rows.append((request.build_absolute_uri(path), guide.get("lastmod", "")))
    for item in LAYOFF_NEWS:
        path = reverse("pages:layoff-news-detail", kwargs={"slug": item["slug"]})
        rows.append((request.build_absolute_uri(path), item.get("published", "")))
    try:
        for story in LayoffStory.objects.order_by("-updated_at").only("slug", "updated_at"):
            rows.append(
                (
                    request.build_absolute_uri(story.get_absolute_url()),
                    story.updated_at.date().isoformat(),
                )
            )
    except Exception:
        logging.getLogger(__name__).exception("sitemap skipped layoff stories")
    list_path = reverse("seekers:list")
    posts = []
    try:
        posts = list(
            JobRequest.objects.order_by("-updated_at").only("slug", "updated_at", "district", "category")
        )
    except Exception:
        logging.getLogger(__name__).exception("sitemap skipped job requests")
    used_districts = {post.district for post in posts}
    used_categories = {post.category for post in posts}
    for value, _label in District.choices:
        if value not in used_districts:
            continue
        loc = request.build_absolute_uri(list_path) + "?" + urlencode({"district": value})
        rows.append((loc, ""))
    for value, _label in Category.choices:
        if value not in used_categories:
            continue
        loc = request.build_absolute_uri(list_path) + "?" + urlencode({"category": value})
        rows.append((loc, ""))
    for post in posts:
        rows.append(
            (
                request.build_absolute_uri(post.get_absolute_url()),
                post.updated_at.date().isoformat(),
            )
        )

    entries = []
    for loc, lastmod in rows:
        ta = loc + ("&" if "?" in loc else "?") + "lang=ta"
        cluster = [
            {"lang": "en-IN", "href": loc},
            {"lang": "ta-IN", "href": ta},
            {"lang": "x-default", "href": loc},
        ]
        entries.append({"loc": loc, "lastmod": lastmod, "alternates": cluster})
        entries.append({"loc": ta, "lastmod": lastmod, "alternates": cluster})
    return entries
