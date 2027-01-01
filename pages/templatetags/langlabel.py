from django import template
from django.urls import reverse
from django.utils.safestring import mark_safe

from pages.seo import localize_path

register = template.Library()

_ICON_SVG = {
    "menu": '<path d="M4 12h16"/><path d="M4 18h16"/><path d="M4 6h16"/>',
    "plus-circle": '<circle cx="12" cy="12" r="10"/><path d="M8 12h8"/><path d="M12 8v8"/>',
    "messages-square": '<path d="M14 9a2 2 0 0 1-2 2H6l-4 4V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2z"/><path d="M18 9h2a2 2 0 0 1 2 2v11l-4-4h-6a2 2 0 0 1-2-2v-1"/>',
    "message-square": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "user-search": '<circle cx="10" cy="8" r="5"/><path d="M2 21a8 8 0 0 1 10.434-7.62"/><circle cx="18" cy="18" r="3"/><path d="m22 22-1.9-1.9"/>',
    "calculator": '<rect width="16" height="20" x="4" y="2" rx="2"/><path d="M8 6h8"/><path d="M16 14v4"/><path d="M16 10h.01"/><path d="M12 10h.01"/><path d="M8 10h.01"/><path d="M12 14h.01"/><path d="M8 14h.01"/><path d="M12 18h.01"/><path d="M8 18h.01"/>',
    "file-text": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "book-open": '<path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>',
    "map-pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "send": '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
    "shield-alert": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="M12 8v4"/><path d="M12 16h.01"/>',
    "life-buoy": '<circle cx="12" cy="12" r="10"/><path d="m4.93 4.93 4.24 4.24"/><path d="m14.83 9.17 4.24-4.24"/><path d="m14.83 14.83 4.24 4.24"/><path d="m9.17 14.83-4.24 4.24"/><circle cx="12" cy="12" r="4"/>',
    "printer": '<path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><path d="M6 9V3a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v6"/><rect x="6" y="14" width="12" height="8" rx="1"/>',
    "copy": '<rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
    "check-circle": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/>',
    "share-2": '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" x2="15.42" y1="13.51" y2="17.49"/><line x1="15.41" x2="8.59" y1="6.51" y2="10.49"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "arrow-right": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "newspaper": '<path d="M4 22h16a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2H8a2 2 0 0 0-2 2v16a2 2 0 0 1-2 2Zm0 0a2 2 0 0 1-2-2v-9c0-1.1.9-2 2-2h2"/><path d="M18 14h-8"/><path d="M15 18h-5"/><path d="M10 6h8v4h-8V6Z"/>',
    "pen-line": '<path d="M12 20h9"/><path d="M16.376 3.622a1 1 0 0 1 3.002 3.002L7.368 18.635a2 2 0 0 1-.855.506l-2.872.838a.5.5 0 0 1-.62-.62l.838-2.872a2 2 0 0 1 .506-.854z"/>',
    "heart": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>',
    "sparkles": '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>',
    "download": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/>',
    "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    "mail": '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
    "user": '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>',
}


@register.filter
def in_lang(label, lang):
    text = str(label)
    if " / " not in text:
        return text
    english, tamil = text.split(" / ", 1)
    return tamil if lang == "ta" else english


@register.filter
def localized(url, lang):
    return localize_path(url, lang)


@register.simple_tag(takes_context=True)
def lang_url(context, name, *args, **kwargs):
    lang = context.get("ui_lang") or "en"
    return localize_path(reverse(name, args=args, kwargs=kwargs), lang)


@register.simple_tag
def icon(name):
    inner = _ICON_SVG.get(name)
    if not inner:
        return ""
    return mark_safe(
        f'<svg class="lucide lucide-{name}" data-lucide="{name}" xmlns="http://www.w3.org/2000/svg" '
        f'width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{inner}</svg>'
    )


@register.simple_tag
def brand_mark(slot="hdr"):
    """Inline Monolith VP Nexus brand emblem with slot-scoped SVG gradient IDs."""
    s = "".join(ch for ch in str(slot) if ch.isalnum()) or "hdr"
    return mark_safe(
        f'<svg class="vp-emblem" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" '
        f'width="36" height="36" aria-hidden="true" focusable="false">'
        f'<defs>'
        f'<linearGradient id="vpbg-{s}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#112a26"/>'
        f'<stop offset="55%" stop-color="#0a1816"/>'
        f'<stop offset="100%" stop-color="#050b0a"/>'
        f'</linearGradient>'
        f'<radialGradient id="vpgw-{s}" cx="78%" cy="25%" r="60%">'
        f'<stop offset="0%" stop-color="#34d399" stop-opacity="0.24"/>'
        f'<stop offset="100%" stop-color="#34d399" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="vpv-{s}" x1="0" y1="0" x2="0.8" y2="1">'
        f'<stop offset="0%" stop-color="#ffffff"/>'
        f'<stop offset="100%" stop-color="#e2e8f0"/>'
        f'</linearGradient>'
        f'<linearGradient id="vpp-{s}" x1="0" y1="1" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#0f766e"/>'
        f'<stop offset="52%" stop-color="#10b981"/>'
        f'<stop offset="100%" stop-color="#6ee7b7"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<rect width="64" height="64" rx="16" fill="url(#vpbg-{s})"/>'
        f'<rect width="64" height="64" rx="16" fill="url(#vpgw-{s})"/>'
        f'<rect x="1" y="1" width="62" height="62" rx="15" fill="none" stroke="rgba(110,231,183,0.34)" stroke-width="1.35"/>'
        f'<polygon points="10.2,17.5 17.8,17.5 23.8,37.8 30.4,17.5 37.8,17.5 27.8,47.5 19.8,47.5" fill="url(#vpv-{s})"/>'
        f'<path fill-rule="evenodd" d="M40.6 17.5 H47.6 C52.7 17.5 55.8 20.8 55.8 25.8 C55.8 31 52.5 34.4 47.2 34.4 H40.5 L36.1 47.5 H29.5 L39.5 17.5 Z M43.9 23.1 L42.0 28.9 H46.5 C48.4 28.9 49.6 27.7 49.6 25.9 C49.6 24.2 48.5 23.1 46.6 23.1 Z" fill="url(#vpp-{s})"/>'
        f'</svg>'
    )
