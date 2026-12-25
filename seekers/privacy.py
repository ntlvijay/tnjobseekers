"""Keep phone numbers off public job posts and comments."""

import re

# Indian mobile numbers, with optional +91 / 91 / 0 prefix and common separators.
PHONE_RE = re.compile(
    r"(?<!\d)"
    r"(?:(?:\+|00)?91[\s.\-]*|0)?"
    r"[6-9](?:[\s.\-]*\d){9}"
    r"(?!\d)"
)
REDACTED = "[phone hidden]"


def phone_hits(text):
    return [match.group(0) for match in PHONE_RE.finditer(text or "")]


def redact_phones(text):
    return PHONE_RE.sub(REDACTED, text or "")
