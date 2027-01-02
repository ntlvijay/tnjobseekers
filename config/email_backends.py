"""Zero-dependency HTTPS email backends for Render Free (where outbound SMTP ports 25/465/587 are blocked).

Supports:
  - Brevo Transactional API v3 (`BREVO_API_KEY`) — 300 free emails/day over HTTPS port 443
  - Resend API (`RESEND_API_KEY`) — 100 free emails/day over HTTPS port 443
"""

from __future__ import annotations

import json
import logging
import urllib.error
import urllib.request
from email.utils import parseaddr

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

logger = logging.getLogger(__name__)


def _split_sender(raw: str) -> tuple[str, str]:
    name, email = parseaddr(raw or "")
    email = email.strip()
    name = name.strip() or "VelaiPechu"
    return name, email


def _brevo_recipients(addrs) -> list[dict[str, str]]:
    parsed: list[dict[str, str]] = []
    for raw in addrs or ():
        name, email = parseaddr(str(raw or ""))
        email = email.strip()
        if email and "@" in email:
            item = {"email": email}
            if name.strip():
                item["name"] = name.strip()
            parsed.append(item)
    return parsed


def _html_alternative(message) -> str:
    for content, mimetype in getattr(message, "alternatives", ()) or ():
        if mimetype == "text/html" and content:
            return str(content)
    return ""


def _clean_subject(raw: str) -> str:
    return " ".join(str(raw or "").splitlines()).strip()


def _valid_addresses(addrs) -> list[str]:
    cleaned: list[str] = []
    for raw in addrs or ():
        s = str(raw or "").strip()
        if s and "@" in s:
            cleaned.append(s)
    return cleaned


def _extract_bodies(message) -> tuple[str, str]:
    body = str(getattr(message, "body", "") or "")
    is_html = getattr(message, "content_subtype", "plain") == "html"
    if is_html:
        return "", body
    return body, _html_alternative(message)


class _HTTPSEmailBackend(BaseEmailBackend):
    endpoint = ""
    provider = ""

    def _build_headers(self) -> dict[str, str]:
        raise NotImplementedError

    def _build_payload(self, message) -> dict:
        raise NotImplementedError

    def _has_credentials(self) -> bool:
        raise NotImplementedError

    def send_messages(self, email_messages):
        if not email_messages:
            return 0
        if not self._has_credentials():
            if not self.fail_silently:
                raise RuntimeError(f"{self.provider} API key is not configured.")
            logger.warning("%s email backend called without API key", self.provider)
            return 0

        raw_timeout = int(getattr(settings, "EMAIL_TIMEOUT", 8) or 8)
        timeout = max(1, min(raw_timeout, 15))
        headers = self._build_headers()
        sent = 0
        for message in email_messages:
            if not _valid_addresses(getattr(message, "to", None)):
                continue
            try:
                payload = self._build_payload(message)
                data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                req = urllib.request.Request(self.endpoint, data=data, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    if 200 <= getattr(resp, "status", 200) < 300:
                        sent += 1
            except urllib.error.HTTPError as exc:
                detail = ""
                try:
                    detail = exc.read()[:240].decode("utf-8", errors="replace").strip()
                except Exception:  # noqa: BLE001
                    detail = ""
                finally:
                    try:
                        exc.close()
                    except Exception:  # noqa: BLE001
                        pass
                logger.warning("%s email delivery failed (HTTP %s): %s", self.provider, exc.code, detail)
                if not self.fail_silently:
                    raise
            except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
                logger.warning("%s email delivery failed: %s", self.provider, exc)
                if not self.fail_silently:
                    raise
        return sent


class BrevoAPIEmailBackend(_HTTPSEmailBackend):
    """Send transactional email via Brevo HTTPS API v3 (https://api.brevo.com/v3/smtp/email)."""

    endpoint = "https://api.brevo.com/v3/smtp/email"
    provider = "Brevo"

    def _api_key(self) -> str:
        return (getattr(settings, "BREVO_API_KEY", "") or "").strip()

    def _has_credentials(self) -> bool:
        return bool(self._api_key())

    def _build_headers(self) -> dict[str, str]:
        return {
            "api-key": self._api_key(),
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "VelaiPechu/1.0",
        }

    def _build_payload(self, message) -> dict:
        from_raw = message.from_email or getattr(settings, "DEFAULT_FROM_EMAIL", "")
        sender_name, sender_email = _split_sender(from_raw)
        if not sender_email:
            raise ValueError("DEFAULT_FROM_EMAIL must include a valid sender email address.")
        to = _brevo_recipients(message.to)
        if not to:
            raise ValueError("Email must include at least one valid 'to' recipient.")
        text_body, html_body = _extract_bodies(message)
        if not text_body and not html_body:
            raise ValueError("Email body cannot be empty.")
        payload: dict = {
            "sender": {"name": sender_name, "email": sender_email},
            "to": to,
            "subject": _clean_subject(message.subject),
        }
        if text_body:
            payload["textContent"] = text_body
        if html_body:
            payload["htmlContent"] = html_body
        cc = _brevo_recipients(getattr(message, "cc", None))
        if cc:
            payload["cc"] = cc
        bcc = _brevo_recipients(getattr(message, "bcc", None))
        if bcc:
            payload["bcc"] = bcc
        if getattr(message, "reply_to", None):
            r_name, r_email = _split_sender(message.reply_to[0])
            if r_email:
                payload["replyTo"] = {"name": r_name, "email": r_email}
        return payload


class ResendAPIEmailBackend(_HTTPSEmailBackend):
    """Send transactional email via Resend HTTPS API (https://api.resend.com/emails)."""

    endpoint = "https://api.resend.com/emails"
    provider = "Resend"

    def _api_key(self) -> str:
        return (getattr(settings, "RESEND_API_KEY", "") or "").strip()

    def _has_credentials(self) -> bool:
        return bool(self._api_key())

    def _build_headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._api_key()}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "VelaiPechu/1.0",
        }

    def _build_payload(self, message) -> dict:
        from_raw = (message.from_email or getattr(settings, "DEFAULT_FROM_EMAIL", "")).strip()
        if not from_raw or "@" not in from_raw:
            raise ValueError("DEFAULT_FROM_EMAIL must include a valid sender email address.")
        to = _valid_addresses(message.to)
        if not to:
            raise ValueError("Email must include at least one valid 'to' recipient.")
        text_body, html_body = _extract_bodies(message)
        if not text_body and not html_body:
            raise ValueError("Email body cannot be empty.")
        payload: dict = {
            "from": from_raw,
            "to": to,
            "subject": _clean_subject(message.subject),
        }
        if text_body:
            payload["text"] = text_body
        if html_body:
            payload["html"] = html_body
        cc = _valid_addresses(getattr(message, "cc", None))
        if cc:
            payload["cc"] = cc
        bcc = _valid_addresses(getattr(message, "bcc", None))
        if bcc:
            payload["bcc"] = bcc
        reply_to = _valid_addresses(getattr(message, "reply_to", None))
        if reply_to:
            payload["reply_to"] = reply_to
        return payload
