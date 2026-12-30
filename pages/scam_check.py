"""Stateless job-scam & fake-HR message checker. Never stores user input."""

import logging
import re

from django.db import DatabaseError

from listings.models import phrase_in_text
from moderation.denylist import denied_hosts_in_text

logger = logging.getLogger(__name__)

SAMPLE_SCAMS = (
    {
        "id": "ats-fee",
        "label_en": "Sample: ₹999 resume/ATS fee",
        "label_ta": "மாதிரி: ₹999 ரெஸ்யூம் கட்டணம்",
        "text": (
            "Hi, your profile is shortlisted for Chennai OMR MNC immediate joining. "
            "Your CV did not pass ATS. Pay ₹999 refundable fee via GPay/UPI within 2 hours to confirm slot. "
            "Contact HR at chennai.hr.hiring@gmail.com or https://wa.me/919876543210"
        ),
    },
    {
        "id": "backdoor",
        "label_en": "Sample: Paid backdoor job",
        "label_ta": "மாதிரி: பணம் கொடுத்து வேலை",
        "text": (
            "100% job guarantee — direct backdoor entry in Coimbatore IT park without interview. "
            "Send Aadhaar photo, PAN card and ₹3500 laptop courier deposit. Join t.me/tn_direct_jobs"
        ),
    },
    {
        "id": "clean",
        "label_en": "Sample: Normal interview mail",
        "label_ta": "மாதிரி: சாதாரண நேர்காணல்",
        "text": (
            "Hello, thank you for applying on careers.examplecompany.com for the Support Analyst role in Chennai. "
            "We would like to schedule a 30-minute technical discussion on Tuesday at 11 AM. "
            "Reply to this official company email with your preferred time."
        ),
    },
)

_HEURISTICS = (
    (
        "fee",
        "high",
        35,
        re.compile(
            r"\b(?:registration\s*fee|processing\s*fee|interview\s*fee|training\s*fee|"
            r"refundable\s*(?:fee|deposit|amount)|security\s*deposit|laptop\s*(?:deposit|courier)|"
            r"uniform\s*(?:fee|amount)|ats\s*(?:fee|charge|rewrite)|pay\s*(?:rs\.?|inr|₹)?\s*\d+|"
            r"(?:send|transfer|deposit)\s+(?:rs\.?|inr|₹)?\s*\d+|"
            r"(?:pay|send|transfer|deposit)\b.{0,32}\b(?:via|through|on|to|using)\s+(?:upi|gpay|google\s*pay|phonepe|paytm)|"
            r"(?:upi|gpay|phonepe|paytm)\s*(?:id|no\.?|number|fee|deposit|payment))\b|₹\s*\d+|கட்டணம்\s*(?:செலுத்த|அனுப்ப|கட்ட)",
            re.IGNORECASE,
        ),
        "Asks for money, deposit, or UPI payment",
        "பணம், டெபாசிட் அல்லது UPI கட்டணம் கேட்கிறது",
        "Real employers do not ask job seekers to pay for interviews, ATS checks, uniforms, or laptop shipping.",
        "உண்மையான நிறுவனங்கள் நேர்காணல், ATS சரிபார்ப்பு, சீருடை அல்லது லேப்டாப் அனுப்ப பணம் கேட்பதில்லை.",
    ),
    (
        "sensitive-id",
        "high",
        30,
        re.compile(
            r"\b(?:aadhaar|aadhar|pan\s*card|bank\s*(?:account|passbook|details)|otp|upi\s*pin|cvv)\b|"
            r"ஆதார்|வங்கி\s*(?:கணக்கு|விவரம்)",
            re.IGNORECASE,
        ),
        "Requests sensitive ID or banking details early",
        "ஆதார், PAN, OTP அல்லது வங்கி விவரம் கேட்கிறது",
        "Never send Aadhaar, PAN photos, OTP, or bank details over WhatsApp/Telegram to 'verify' a job slot.",
        "வேலையை உறுதிப்படுத்த ஆதார், PAN படம், OTP அல்லது வங்கி விவரங்களை WhatsApp/Telegram-இல் அனுப்ப வேண்டாம்.",
    ),
    (
        "guarantee",
        "high",
        25,
        re.compile(
            r"\b(?:100%\s*job\s*guarantee|guaranteed\s*(?:job|placement|interview)|backdoor\s*entry|"
            r"direct\s*joining\s*without\s*interview|no\s*interview\s*direct|daily\s*earn|earn\s*(?:rs\.?|₹)?\s*\d{4,}\s*daily)\b|"
            r"பின்வாசல்|நேர்காணல்\s*இல்லாமல்|உத்தரவாத\s*வேலை",
            re.IGNORECASE,
        ),
        "Promises 'guaranteed' or 'backdoor' job entry",
        "'உத்தரவாத வேலை' அல்லது 'பின்வாசல் சேர்வு' எனக் கூறுகிறது",
        "Claims of backdoor entry, guaranteed placement, or high daily WFH pay are standard layoff-scam hooks.",
        "பின்வாசல் வேலை, 100% உத்தரவாதம் அல்லது தினசரி அதிக வருமானம் என்பது வழக்கமான வேலை மோசடிப் பொறி.",
    ),
    (
        "free-mail",
        "medium",
        20,
        re.compile(
            r"[a-z0-9._%+-]+@(?:gmail|yahoo|outlook|hotmail|rediffmail)\.com\b",
            re.IGNORECASE,
        ),
        "Uses a free personal email address (Gmail/Yahoo/Outlook)",
        "இலவச தனிப்பட்ட மின்னஞ்சல் (Gmail/Yahoo) பயன்படுத்துகிறது",
        "A free email is a warning only when the sender claims to be company HR. Small local shops often use Gmail.",
        "நிறுவன HR எனக் கூறினால் மட்டுமே இலவச மின்னஞ்சல் எச்சரிக்கை. சிறிய உள்ளூர் கடைகள் Gmail பயன்படுத்தலாம்.",
    ),
    (
        "chat-app",
        "medium",
        15,
        re.compile(r"\b(?:whatsapp|telegram)\b|வாட்ஸ்அப்|டெலிகிராம்", re.IGNORECASE),
        "Asks you to continue on WhatsApp or Telegram",
        "WhatsApp அல்லது Telegram-இல் தொடரச் சொல்கிறது",
        "A genuine employer can share an official career page. Chat-only hiring is a common scam path.",
        "உண்மையான நிறுவனம் அதிகாரப்பூர்வ பணிப்பக்கத்தைத் தரலாம். அரட்டை செயலியில் மட்டும் வேலை என்பது மோசடிப் பாதை.",
    ),
    (
        "urgency",
        "medium",
        15,
        re.compile(
            r"\b(?:within\s*\d+\s*(?:hours?|hrs?|minutes?|mins?)|last\s*few\s*slots?|urgent\s*pay|"
            r"confirm\s*(?:your\s*)?slot\s*(?:today|now|immediately)|limited\s*seats?)\b",
            re.IGNORECASE,
        ),
        "Creates artificial urgency to rush a decision",
        "அவசரப்படுத்தி உடனடியாக முடிவு எடுக்க அழுத்தம் தருகிறது",
        "Scammers push 1–2 hour deadlines so you do not verify the company or ask a friend first.",
        "நிறுவனத்தைச் சரிபார்க்கவோ நண்பரிடம் கேட்கவோ நேரம் தராமல் அவசரப்படுத்துவது மோசடியின் அறிகுறி.",
    ),
    (
        "forms-link",
        "medium",
        15,
        re.compile(r"(?:docs\.google\.com/forms|forms\.gle|maps\.google\.com|goo\.gl/maps)", re.IGNORECASE),
        "Routes through Google Forms or Google Maps instead of a career page",
        "நிறுவனப் பக்கத்திற்குப் பதில் Google Form / Maps இணைப்பைத் தருகிறது",
        "Verify the opening directly on the company's official https:// website before sharing personal data.",
        "தனிப்பட்ட விவரங்களைப் பகிரும் முன் அந்த நிறுவனத்தின் அதிகாரப்பூர்வ இணையதளத்தில் வேலை உள்ளதா எனச் சரிபார்க்கவும்.",
    ),
)


def analyze_message(raw_text):
    """Analyze pasted HR text or URL. Stateless — never writes to DB."""
    text = (raw_text or "").strip()[:4000]
    if not text:
        return None

    flags = []
    score = 0

    # 1. Existing denylist hosts (WhatsApp, Telegram, URL shorteners).
    denied_hosts = denied_hosts_in_text(text)
    if denied_hosts:
        score += 30
        host_list = ", ".join(sorted(set(denied_hosts)))
        flags.append(
            {
                "severity": "high",
                "title_en": f"Chat-app or shortened link detected ({host_list})",
                "title_ta": f"அரட்டை செயலி அல்லது சுருக்கப்பட்ட இணைப்பு ({host_list})",
                "detail_en": "Legitimate recruiters share an official company career page, not only WhatsApp, Telegram, or bit.ly links.",
                "detail_ta": "உண்மையான நிறுவனங்கள் WhatsApp, Telegram அல்லது சுருக்கப்பட்ட இணைப்புக்குப் பதில் அதிகாரப்பூர்வ பணிப்பக்கத்தைத் தரும்.",
            }
        )

    # 2. Active moderation BlockedPhrase rules from DB (read-only; degrade cleanly on DB outage).
    from moderation.models import BlockedPhrase

    block_hits = []
    flag_hits = []
    try:
        for row in BlockedPhrase.objects.filter(is_active=True).only("phrase", "severity"):
            if phrase_in_text(row.phrase, text):
                if row.severity == BlockedPhrase.Severity.BLOCK:
                    block_hits.append(row.phrase)
                else:
                    flag_hits.append(row.phrase)
    except DatabaseError:
        logger.warning("scam_check: database unavailable for BlockedPhrase lookup")

    if block_hits:
        score += 35
        joined = ", ".join(sorted(set(block_hits))[:6])
        flags.append(
            {
                "severity": "high",
                "title_en": f"Blocked scam wording matched: {joined}",
                "title_ta": f"தடைசெய்யப்பட்ட மோசடிச் சொற்கள்: {joined}",
                "detail_en": "These phrases match patterns that வேலைPechu blocks to protect Tamil Nadu job seekers.",
                "detail_ta": "தமிழ்நாட்டு வேலை தேடுபவர்களைப் பாதுகாக்க வேலைPechu தடைசெய்யும் சொற்கள் இதில் உள்ளன.",
            }
        )
    elif flag_hits:
        score += 15
        joined = ", ".join(sorted(set(flag_hits))[:6])
        flags.append(
            {
                "severity": "medium",
                "title_en": f"Caution wording matched: {joined}",
                "title_ta": f"கவனிக்க வேண்டிய சொற்கள்: {joined}",
                "detail_en": "Verify this offer directly on the employer's official website before taking action.",
                "detail_ta": "நடவடிக்கை எடுக்கும் முன் அந்த நிறுவனத்தின் அதிகாரப்பூர்வ தளத்தில் சரிபார்க்கவும்.",
            }
        )

    # 3. Layoff-specific heuristic rules.
    for _code, severity, weight, pattern, title_en, title_ta, detail_en, detail_ta in _HEURISTICS:
        if _code == "free-mail" and not re.search(
            r"\b(?:hr|human resources|mnc|shortlisted|interview|company)\b|நிறுவன|நேர்காணல்",
            text,
            re.IGNORECASE,
        ):
            continue
        if pattern.search(text):
            score += weight
            flags.append(
                {
                    "severity": severity,
                    "title_en": title_en,
                    "title_ta": title_ta,
                    "detail_en": detail_en,
                    "detail_ta": detail_ta,
                }
            )

    score = min(100, score)
    if score >= 50 or any(f["severity"] == "high" for f in flags):
        level = "high"
    elif score >= 15:
        level = "medium"
    else:
        level = "low"

    return {
        "level": level,
        "score": score,
        "flags": flags,
        "flag_count": len(flags),
    }
