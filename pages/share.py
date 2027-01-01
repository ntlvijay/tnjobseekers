"""WhatsApp / LinkedIn / Copy-link share payloads for VelaiPechu pages."""

from urllib.parse import quote

SITE_URL = "https://velaipechu.com"
SITE_URL_TA = "https://velaipechu.com/?lang=ta"
YOUTUBE_SHORT = "https://www.youtube.com/shorts/0YkQVpjcPG4"
TEXT_EN = (
    "வேலைPechu — public job talk for Tamil Nadu. Post what you need. No fee. "
    + SITE_URL
)
TEXT_TA = (
    "வேலைPechu — தமிழ்நாட்டில் வேலை தேடுபவர்களுக்கான பொதுப் பலகை. "
    "தேவையான பணியைப் பதிவிடுங்கள். கட்டணம் இல்லை. "
    + SITE_URL_TA
)
INSTAGRAM_EN = (
    "வேலைPechu\nPublic job talk for Tamil Nadu.\nNo fee. No CV upload.\n" + SITE_URL
)
INSTAGRAM_TA = (
    "வேலைPechu\nதமிழ்நாட்டு வேலைத் தேவைகளுக்கான பொதுப் பலகை.\n"
    "கட்டணம் இல்லை. ரெஸ்யூம் ஏற்றம் இல்லை.\n" + SITE_URL_TA
)


def share_payload(lang="en", *, request=None, title=None, text=None):
    """Build WhatsApp / LinkedIn / Copy-link / Web Share payload for the current page."""
    tamil = lang == "ta"
    if request is not None:
        from pages.seo import canonical_url

        url = canonical_url(request)
    else:
        url = SITE_URL_TA if tamil else SITE_URL

    clean_title = (title or "").strip()
    if text:
        share_text = f"{text.strip()} {url}"
    elif clean_title:
        if tamil:
            share_text = f"{clean_title} — வேலைPechu\n{url}"
        else:
            share_text = f"{clean_title} — வேலைPechu\n{url}"
    else:
        if request is not None and request.path != "/":
            share_text = (
                f"வேலைPechu — தமிழ்நாடு வேலை & பணிநீக்க உதவி: {url}"
                if tamil
                else f"வேலைPechu — Free Tamil Nadu career & layoff tools: {url}"
            )
        else:
            share_text = TEXT_TA if tamil else TEXT_EN

    if clean_title:
        instagram = f"{clean_title}\nவேலைPechu\n{url}"
    else:
        instagram = INSTAGRAM_TA if tamil else INSTAGRAM_EN

    return {
        "url": url,
        "title": clean_title or "வேலைPechu",
        "text": share_text,
        "instagram": instagram,
        "whatsapp": "https://api.whatsapp.com/send?text=" + quote(share_text),
        "linkedin": "https://www.linkedin.com/sharing/share-offsite/?url=" + quote(url, safe=""),
        "youtube": YOUTUBE_SHORT,
    }


def post_share_payload(request, post, lang="en"):
    """Build WhatsApp / LinkedIn / Copy-link share payload for an individual JobRequest."""
    from pages.seo import choice_label, localize_path, title_with_place

    url = request.build_absolute_uri(localize_path(post.get_absolute_url(), lang))
    place = choice_label(post.get_district_display(), lang)
    place_en = choice_label(post.get_district_display(), "en")
    place_ta = choice_label(post.get_district_display(), "ta")
    headline = title_with_place(post.public_title, place, place_en, place_ta)
    status = choice_label(post.get_situation_display(), lang) if post.situation != "open" else ""
    tag = f" ({status})" if status else ""
    if lang == "ta":
        text = (
            f"{headline}{tag}\n"
            f"வேலைPechu பொது உரையாடலில் பதிலளிக்கவும் (கட்டணம் இல்லை): {url}"
        )
        social = (
            f"{headline}{tag}\n"
            f"தமிழ்நாட்டில் வேலை தேடுகிறேன். பொருத்தமான வாய்ப்பு தெரிந்தால் பொதுவில் பதிலளிக்கவும்:\n{url}\n"
            f"#TamilNaduJobs #Velaipechu"
        )
    else:
        text = (
            f"{headline}{tag}\n"
            f"Reply publicly on வேலைPechu (no fee): {url}"
        )
        social = (
            f"{headline}{tag}\n"
            f"Looking for work in Tamil Nadu. If your office has an opening, please reply publicly here:\n{url}\n"
            f"#TamilNaduJobs #Velaipechu"
        )
    return {
        "url": url,
        "title": post.public_title,
        "text": text,
        "social": social,
        "whatsapp": "https://api.whatsapp.com/send?text=" + quote(text),
        "linkedin": "https://www.linkedin.com/sharing/share-offsite/?url=" + quote(url, safe=""),
    }
