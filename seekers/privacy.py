"""Keep phone numbers off public job posts and comments."""

import re

# Indian mobile numbers, with optional +91 / (+91) / 91 / 0 prefix and common separators.
_SEP = r"[\s.\-\u2010-\u2015]"
PHONE_RE = re.compile(
    r"(?<!\d)"
    rf"(?:(?:\(\s*(?:\+|00)?91\s*\)|(?:\+|00)?91){_SEP}*|0)?"
    rf"[6-9](?:{_SEP}*\d){{9}}"
    r"(?!\d)"
)
REDACTED = "[phone hidden]"


def phone_hits(text):
    return [match.group(0) for match in PHONE_RE.finditer(text or "")]


def redact_phones(text):
    return PHONE_RE.sub(REDACTED, text or "")
