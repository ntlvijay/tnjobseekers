"""Canonical URLs, hreflang, and JSON-LD for English + Tamil pages."""

from __future__ import annotations

import json
import logging
from urllib.parse import urlencode

from listings.choices import Category, District
from pages.language import current_lang


SITE_NAME = "வேலைPechu"
SITE_NAME_EN = "Velaipechu"
SITE_LASTMOD = "2026-12-31"
INDEX_DIRECTIVE = "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1"
NOINDEX_DIRECTIVE = "noindex, follow"
CANONICAL_KEYS = ("district", "category", "situation", "page", "q")
_VALID_DISTRICTS = frozenset(value for value, _label in District.choices)
_VALID_CATEGORIES = frozenset(value for value, _label in Category.choices)
_VALID_SITUATIONS = frozenset({"open", "immediate", "layoff", "notice", "fresher", "ready"})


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
        has_tamil = any("\u0b80" <= ch <= "\u0bff" for ch in loc)
        return f"{base} — {loc}" if has_tamil else f"{base} in {loc}"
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


def _normalized_page(raw):
    text = (raw or "").strip()
    if text.isascii() and text.isdigit():
        num = int(text)
        if num >= 2:
            return str(num)
    return ""


def _query_pairs(request, lang):
    pairs = []
    path = request.path
    if path == "/requests/":
        district = (request.GET.get("district") or "").strip()
        if district in _VALID_DISTRICTS:
            pairs.append(("district", district))
        category = (request.GET.get("category") or "").strip()
        if category in _VALID_CATEGORIES:
            pairs.append(("category", category))
        situation = (request.GET.get("situation") or "").strip()
        if situation in _VALID_SITUATIONS:
            pairs.append(("situation", situation))
        page = _normalized_page(request.GET.get("page"))
        if page:
            pairs.append(("page", page))
        query = (request.GET.get("q") or "").strip()
        if query:
            pairs.append(("q", query))
    elif path == "/layoff/stories/":
        page = _normalized_page(request.GET.get("page"))
        if page:
            pairs.append(("page", page))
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
    if (
        path.startswith("/accounts/")
        or path.startswith("/admin/")
        or path.startswith("/health/")
        or path.startswith("/ping/")
        or path.startswith("/messages/")
        or path.startswith("/members/")
    ):
        return NOINDEX_DIRECTIVE
    if path in {"/requests/new/", "/layoff/stories/new/", "/lang/", "/feed/"} or path.endswith("/edit/") or path.endswith("/delete/"):
        return NOINDEX_DIRECTIVE
    posted = request.GET.get("posted")
    district = (request.GET.get("district") or "").strip()
    category = (request.GET.get("category") or "").strip()
    situation = (request.GET.get("situation") or "").strip()
    stage = (request.GET.get("stage") or "").strip()
    sector = (request.GET.get("sector") or "").strip()
    query = (request.GET.get("q") or "").strip()
    active_facets = sum(1 for val in (district, category, situation, stage, sector) if val)
    if posted or query or active_facets > 1:
        return NOINDEX_DIRECTIVE
    if path in {"/requests/", "/layoff/stories/"}:
        raw_page = (request.GET.get("page") or "").strip()
        if raw_page and not (raw_page.isascii() and raw_page.isdigit() and int(raw_page) >= 1):
            return NOINDEX_DIRECTIVE
    if path == "/requests/":
        if (
            district
            or situation
            or (category and category not in _VALID_CATEGORIES)
        ):
            return NOINDEX_DIRECTIVE
    if path == "/layoff/stories/" and active_facets >= 1:
        return NOINDEX_DIRECTIVE
    return INDEX_DIRECTIVE


def dumps_ld(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def graph_ld(*nodes):
    """Wrap multiple Schema.org nodes into a clean @graph without duplicate inner @context."""
    cleaned = []
    for node in nodes:
        if not node:
            continue
        item = dict(node)
        item.pop("@context", None)
        cleaned.append(item)
    return {"@context": "https://schema.org", "@graph": cleaned}


def _iso_ist(value):
    text = (value or "").strip()
    if len(text) == 10 and text[4] == "-" and text[7] == "-":
        return f"{text}T09:00:00+05:30"
    return text


def website_graph(request):
    lang = current_lang(request)
    home = f"{origin(request)}/"
    logo = request.build_absolute_uri("/static/logo.png")
    desc = (
        "தமிழ்நாட்டில் வேலை தேடுபவர்களுக்கான பொது வேலைத் தேவைகள், பணிநீக்க உதவி, மாவட்ட வழிகாட்டிகள் "
        "மற்றும் இலவச சம்பள, PF, செட்டில்மென்ட் கருவிகள். கட்டண வேலைவாய்ப்பு முகமை அல்ல."
        if lang == "ta"
        else (
            "Independent Tamil Nadu job request community, layoff support, district hiring guides, "
            "and free salary, PF, and settlement calculators. Not a placement agency."
        )
    )
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": f"{home}#website",
        "name": SITE_NAME,
        "alternateName": [SITE_NAME_EN, "வேலைப்பேச்சு", "TN Job Search", "TN வேலை"],
        "url": home,
        "inLanguage": ["en-IN", "ta-IN"],
        "description": desc,
        "potentialAction": {
            "@type": "SearchAction",
            "target": f"{origin(request)}/requests/?q={{search_term_string}}",
            "query-input": "required name=search_term_string",
        },
        "publisher": {
            "@type": "Organization",
            "@id": f"{home}#organization",
            "name": SITE_NAME,
            "alternateName": SITE_NAME_EN,
            "url": home,
            "logo": {
                "@type": "ImageObject",
                "url": logo,
                "width": 512,
                "height": 512,
            },
            "areaServed": {"@type": "AdministrativeArea", "name": "Tamil Nadu, India"},
        },
    }


def collection_ld(request, name, description=None, about=None):
    """Build bilingual CollectionPage schema aligned with the page canonical URL."""
    lang = current_lang(request)
    url = canonical_url(request)
    node = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": name,
        "url": url,
        "inLanguage": "ta-IN" if lang == "ta" else "en-IN",
    }
    if description:
        node["description"] = description
    if about:
        node["about"] = about
    return node


def item_list_ld(request, name, items):
    """Build Schema.org ItemList with localized same-origin item URLs."""
    lang = current_lang(request)
    site_root = origin(request)
    elements = []
    for index, entry in enumerate(items, start=1):
        item_url = entry["url"]
        if lang == "ta" and isinstance(item_url, str) and item_url.startswith(site_root):
            item_url = localize_path(item_url, "ta")
        elements.append(
            {
                "@type": "ListItem",
                "position": index,
                "name": entry["name"],
                "url": item_url,
            }
        )
    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": name,
        "numberOfItems": len(elements),
        "itemListElement": elements,
    }


def article_ld(
    request,
    headline,
    description,
    date_published,
    *,
    date_modified=None,
    image_url=None,
    section=None,
    is_news=False,
    citations=None,
    word_count=None,
    dateline=None,
    author_name=None,
):
    """Build unified Article / NewsArticle schema with IST timestamps and publisher @id."""
    lang = current_lang(request)
    url = canonical_url(request)
    home = f"{origin(request)}/"
    logo = request.build_absolute_uri("/static/logo.png")
    pub_iso = _iso_ist(date_published)
    mod_iso = _iso_ist(date_modified or date_published)
    node = {
        "@context": "https://schema.org",
        "@type": "NewsArticle" if is_news else "Article",
        "headline": headline,
        "description": description,
        "datePublished": pub_iso,
        "dateModified": mod_iso,
        "mainEntityOfPage": url,
        "url": url,
        "inLanguage": "ta-IN" if lang == "ta" else "en-IN",
        "author": {
            "@type": "Organization",
            "name": author_name or (f"{SITE_NAME} Career Desk" if is_news else SITE_NAME),
        },
        "publisher": {
            "@type": "Organization",
            "@id": f"{home}#organization",
            "name": SITE_NAME,
            "logo": {"@type": "ImageObject", "url": logo, "width": 512, "height": 512},
        },
    }
    if section:
        node["articleSection"] = section
    if dateline:
        node["dateline"] = dateline
    if word_count:
        node["wordCount"] = int(word_count)
    if image_url:
        node["image"] = [{"@type": "ImageObject", "url": image_url, "width": 1200, "height": 630}]
    if citations:
        node["citation"] = list(citations)
    return node


def faq_ld(pairs):
    """Build FAQPage schema from (question, answer) pairs matching visible page copy."""
    entities = []
    for q, a in pairs:
        q_clean = " ".join((q or "").split())
        a_clean = " ".join((a or "").split())
        if not q_clean or not a_clean:
            continue
        entities.append(
            {
                "@type": "Question",
                "name": q_clean,
                "acceptedAnswer": {"@type": "Answer", "text": a_clean},
            }
        )
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": entities,
    }


def tool_ld(request, name, description, category="UtilitiesApplication"):
    """Build WebApplication schema for free calculators and checkers."""
    lang = current_lang(request)
    home = f"{origin(request)}/"
    return {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": name,
        "description": description,
        "url": canonical_url(request),
        "applicationCategory": category,
        "operatingSystem": "Any",
        "isAccessibleForFree": True,
        "inLanguage": "ta-IN" if lang == "ta" else "en-IN",
        "areaServed": {"@type": "Country", "name": "India"},
        "provider": {
            "@type": "Organization",
            "@id": f"{home}#organization",
            "name": SITE_NAME,
            "url": home,
        },
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"},
    }


def breadcrumb_ld(request, crumbs):
    lang = current_lang(request)
    site_root = origin(request)
    items = []
    for index, crumb in enumerate(crumbs, start=1):
        item_url = crumb["url"]
        if lang == "ta" and isinstance(item_url, str) and item_url.startswith(site_root):
            item_url = localize_path(item_url, "ta")
        items.append(
            {
                "@type": "ListItem",
                "position": index,
                "name": crumb["name"],
                "item": item_url,
            }
        )
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def discussion_ld(request, post, comment_count=0):
    lang = current_lang(request)
    text = " ".join(post.public_description.split())
    url = request.build_absolute_uri(localize_path(post.get_absolute_url(), lang))
    home = f"{origin(request)}/"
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
        "interactionStatistic": {
            "@type": "InteractionCounter",
            "interactionType": "https://schema.org/CommentAction",
            "userInteractionCount": comment_count,
        },
        "isPartOf": {"@type": "WebSite", "@id": f"{home}#website", "name": SITE_NAME, "url": home},
        "inLanguage": "ta-IN" if lang == "ta" else "en-IN",
    }


def sitemap_pairs(request):
    """Yield dicts with loc, lastmod, and hreflang cluster for each indexable URL."""
    from django.urls import reverse
    from pages.districts_data import DISTRICT_LASTMOD
    from pages.guides import GUIDES
    from pages.layoff_data import LAYOFF_GUIDES, LAYOFF_LASTMOD
    from pages.layoff_news_data import LAYOFF_NEWS
    from seekers.models import JobRequest, LayoffStory

    latest_news_date = max(
        (item.get("lastmod") or item.get("published", SITE_LASTMOD) for item in LAYOFF_NEWS),
        default=SITE_LASTMOD,
    )
    latest_guide_date = max(
        (g.get("lastmod", SITE_LASTMOD) for g in GUIDES),
        default=SITE_LASTMOD,
    )
    layoff_section_lastmod = max(LAYOFF_LASTMOD, latest_news_date)

    story_rows = []
    latest_story_date = SITE_LASTMOD
    try:
        for story in LayoffStory.objects.order_by("-updated_at").only("slug", "updated_at"):
            d = story.updated_at.date().isoformat()
            if d > latest_story_date:
                latest_story_date = d
            story_rows.append(
                (request.build_absolute_uri(story.get_absolute_url()), d, True)
            )
    except Exception:
        logging.getLogger(__name__).exception("sitemap skipped layoff stories")

    post_rows = []
    latest_post_date = SITE_LASTMOD
    try:
        for post in JobRequest.objects.order_by("-updated_at").only("slug", "updated_at"):
            d = post.updated_at.date().isoformat()
            if d > latest_post_date:
                latest_post_date = d
            post_rows.append(
                (request.build_absolute_uri(post.get_absolute_url()), d, True)
            )
    except Exception:
        logging.getLogger(__name__).exception("sitemap skipped job requests")

    home_lastmod = max(
        SITE_LASTMOD,
        DISTRICT_LASTMOD,
        layoff_section_lastmod,
        latest_guide_date,
        latest_story_date,
        latest_post_date,
    )

    static_rows = [
        ("home", home_lastmod),
        ("pages:ctc", SITE_LASTMOD),
        ("pages:resume", SITE_LASTMOD),
        ("pages:district-index", DISTRICT_LASTMOD),
        ("pages:layoff-hub", layoff_section_lastmod),
        ("pages:layoff-news-index", latest_news_date),
        ("pages:layoff-tracker", layoff_section_lastmod),
        ("stories:list", latest_story_date),
        ("pages:layoff-settlement", LAYOFF_LASTMOD),
        ("pages:layoff-pf-calc", LAYOFF_LASTMOD),
        ("pages:layoff-notice-buyout", LAYOFF_LASTMOD),
        ("pages:layoff-scam-check", LAYOFF_LASTMOD),
        ("pages:layoff-decoder", LAYOFF_LASTMOD),
        ("pages:guide-index", latest_guide_date),
        ("seekers:list", latest_post_date),
    ]
    # Utility & legal pages stay crawlable (with hreflang alternates) without doubling crawl budget.
    single_locale_names = [
        "pages:about",
        "pages:disclaimer",
        "pages:privacy",
    ]
    rows = []
    for name, lastmod in static_rows:
        path = reverse(name)
        rows.append((request.build_absolute_uri(path), lastmod, True))
    for name in single_locale_names:
        path = reverse(name)
        rows.append((request.build_absolute_uri(path), SITE_LASTMOD, False))

    for value, _label in District.choices:
        path = reverse("pages:district-detail", kwargs={"district": value})
        rows.append((request.build_absolute_uri(path), DISTRICT_LASTMOD, True))
    for guide in GUIDES:
        path = reverse("pages:guide-detail", kwargs={"slug": guide["slug"]})
        rows.append((request.build_absolute_uri(path), guide.get("lastmod", SITE_LASTMOD), True))
    for guide in LAYOFF_GUIDES:
        path = reverse("pages:layoff-guide-detail", kwargs={"slug": guide["slug"]})
        rows.append((request.build_absolute_uri(path), guide.get("lastmod", LAYOFF_LASTMOD), True))
    for item in LAYOFF_NEWS:
        path = reverse("pages:layoff-news-detail", kwargs={"slug": item["slug"]})
        rows.append(
            (
                request.build_absolute_uri(path),
                item.get("lastmod") or item.get("published", SITE_LASTMOD),
                True,
            )
        )
    rows.extend(story_rows)
    rows.extend(post_rows)

    entries = []
    for loc, lastmod, include_ta in rows:
        ta = loc + ("&" if "?" in loc else "?") + "lang=ta"
        cluster = [
            {"lang": "en-IN", "href": loc},
            {"lang": "ta-IN", "href": ta},
            {"lang": "x-default", "href": loc},
        ]
        entries.append({"loc": loc, "lastmod": lastmod, "alternates": cluster})
        if include_ta:
            entries.append({"loc": ta, "lastmod": lastmod, "alternates": cluster})
    return entries
