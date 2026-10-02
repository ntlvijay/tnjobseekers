"""WhatsApp / Instagram-ready share text for the public .com."""

from urllib.parse import quote

SITE_URL = "https://velaipechu.com"
YOUTUBE_SHORT = "https://www.youtube.com/shorts/0YkQVpjcPG4"
TEXT_EN = (
    "வேலைPechu — public job talk for Tamil Nadu. Post what you need. No fee. "
    + SITE_URL
)
TEXT_TA = (
    "வேலைPechu — தமிழ்நாட்டில் வேலை தேடுபவர்களுக்கான பொதுப் பலகை. "
    "தேவையான பணியைப் பதிவிடுங்கள். கட்டணம் இல்லை. "
    + SITE_URL
)
INSTAGRAM_EN = (
    "வேலைPechu\nPublic job talk for Tamil Nadu.\nNo fee. No CV upload.\n" + SITE_URL
)
INSTAGRAM_TA = (
    "வேலைPechu\nதமிழ்நாட்டு வேலைத் தேவைகளுக்கான பொதுப் பலகை.\n"
    "கட்டணம் இல்லை. ரெஸ்யூம் ஏற்றம் இல்லை.\n" + SITE_URL
)


def share_payload(lang="en"):
    tamil = lang == "ta"
    text = TEXT_TA if tamil else TEXT_EN
    instagram = INSTAGRAM_TA if tamil else INSTAGRAM_EN
    return {
        "url": SITE_URL,
        "text": text,
        "instagram": instagram,
        "whatsapp": "https://api.whatsapp.com/send?text=" + quote(text),
        "youtube": YOUTUBE_SHORT,
    }
