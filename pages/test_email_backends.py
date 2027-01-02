"""Tests for zero-dependency Brevo & Resend HTTPS email backends (Render Free port-443 delivery)."""

from __future__ import annotations

import io
import json
import urllib.error
from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.core.mail import EmailMessage, EmailMultiAlternatives, send_mail
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from config.settings import _is_email_configured


def _mock_http_ok(status: int = 201):
    resp = MagicMock()
    resp.status = status
    cm = MagicMock()
    cm.__enter__.return_value = resp
    cm.__exit__.return_value = False
    return cm


class HTTPSEmailBackendsTests(SimpleTestCase):
    @override_settings(
        EMAIL_BACKEND="config.email_backends.BrevoAPIEmailBackend",
        BREVO_API_KEY="xkeysib-test-token",
        DEFAULT_FROM_EMAIL="VelaiPechu <noreply@velaipechu.com>",
        EMAIL_TIMEOUT=6,
    )
    def test_brevo_backend_sends_valid_v3_https_request(self):
        captured = {}

        def fake_urlopen(req, timeout=None):
            captured["url"] = req.full_url
            captured["headers"] = {k.lower(): v for k, v in req.header_items()}
            captured["body"] = json.loads(req.data.decode("utf-8"))
            captured["timeout"] = timeout
            return _mock_http_ok(201)

        with patch("config.email_backends.urllib.request.urlopen", side_effect=fake_urlopen):
            msg = EmailMultiAlternatives(
                subject="[வேலைPechu] Password reset\n",
                body="Reset link here",
                to=["Ravi Kumar <member@example.com>"],
                reply_to=["support@velaipechu.com"],
            )
            msg.attach_alternative("<p>Reset link</p>", "text/html")
            count = msg.send()

        self.assertEqual(count, 1)
        self.assertEqual(captured["url"], "https://api.brevo.com/v3/smtp/email")
        self.assertEqual(captured["headers"]["api-key"], "xkeysib-test-token")
        self.assertEqual(captured["timeout"], 6)
        self.assertEqual(captured["body"]["subject"], "[வேலைPechu] Password reset")
        self.assertEqual(captured["body"]["sender"], {"name": "VelaiPechu", "email": "noreply@velaipechu.com"})
        self.assertEqual(
            captured["body"]["to"],
            [{"email": "member@example.com", "name": "Ravi Kumar"}],
        )
        self.assertEqual(captured["body"]["htmlContent"], "<p>Reset link</p>")
        self.assertEqual(captured["body"]["replyTo"]["email"], "support@velaipechu.com")

    @override_settings(
        EMAIL_BACKEND="config.email_backends.BrevoAPIEmailBackend",
        BREVO_API_KEY="xkeysib-test-token",
        DEFAULT_FROM_EMAIL="VelaiPechu <noreply@velaipechu.com>",
        EMAIL_TIMEOUT=99,
    )
    def test_html_only_email_omits_empty_text_and_clamps_timeout(self):
        captured = {}

        def fake_urlopen(req, timeout=None):
            captured["body"] = json.loads(req.data.decode("utf-8"))
            captured["timeout"] = timeout
            return _mock_http_ok(201)

        with patch("config.email_backends.urllib.request.urlopen", side_effect=fake_urlopen):
            msg = EmailMessage(
                subject="HTML notice",
                body="<p>Welcome</p>",
                to=["member@example.com"],
            )
            msg.content_subtype = "html"
            self.assertEqual(msg.send(), 1)

        self.assertEqual(captured["timeout"], 15)
        self.assertNotIn("textContent", captured["body"])
        self.assertEqual(captured["body"]["htmlContent"], "<p>Welcome</p>")

    @override_settings(
        EMAIL_BACKEND="config.email_backends.ResendAPIEmailBackend",
        RESEND_API_KEY="re_test_token",
        DEFAULT_FROM_EMAIL="VelaiPechu <noreply@velaipechu.com>",
        EMAIL_TIMEOUT=7,
    )
    def test_resend_backend_sends_valid_https_request(self):
        captured = {}

        def fake_urlopen(req, timeout=None):
            captured["url"] = req.full_url
            captured["headers"] = {k.lower(): v for k, v in req.header_items()}
            captured["body"] = json.loads(req.data.decode("utf-8"))
            captured["timeout"] = timeout
            return _mock_http_ok(200)

        with patch("config.email_backends.urllib.request.urlopen", side_effect=fake_urlopen):
            msg = EmailMessage(
                subject="[வேலைPechu] New message request",
                body="Hello from Madurai",
                to=["ravi@example.com"],
                cc=["invalid-no-at"],
            )
            count = msg.send()

        self.assertEqual(count, 1)
        self.assertEqual(captured["url"], "https://api.resend.com/emails")
        self.assertEqual(captured["headers"]["authorization"], "Bearer re_test_token")
        self.assertEqual(captured["timeout"], 7)
        self.assertEqual(captured["body"]["from"], "VelaiPechu <noreply@velaipechu.com>")
        self.assertEqual(captured["body"]["to"], ["ravi@example.com"])
        self.assertNotIn("cc", captured["body"])

    @override_settings(
        EMAIL_BACKEND="config.email_backends.BrevoAPIEmailBackend",
        BREVO_API_KEY="xkeysib-test-token",
    )
    def test_fail_silently_swallows_network_and_http_errors(self):
        with patch(
            "config.email_backends.urllib.request.urlopen",
            side_effect=urllib.error.URLError("timeout"),
        ):
            sent = send_mail("Sub", "Body", "noreply@velaipechu.com", ["a@example.com"], fail_silently=True)
            self.assertEqual(sent, 0)
            with self.assertRaises(urllib.error.URLError):
                send_mail("Sub", "Body", "noreply@velaipechu.com", ["a@example.com"], fail_silently=False)

        http_err = urllib.error.HTTPError(
            "https://api.brevo.com/v3/smtp/email",
            400,
            "Bad Request",
            {},
            io.BytesIO(b'{"code":"invalid_parameter","message":"sender not verified"}'),
        )
        with patch("config.email_backends.urllib.request.urlopen", side_effect=http_err):
            sent = send_mail("Sub", "Body", "noreply@velaipechu.com", ["a@example.com"], fail_silently=True)
            self.assertEqual(sent, 0)

    def test_is_email_configured_checks_credentials(self):
        self.assertFalse(_is_email_configured("django.core.mail.backends.dummy.EmailBackend", "k", "r", "h"))
        self.assertFalse(_is_email_configured("config.email_backends.BrevoAPIEmailBackend", "", "r", ""))
        self.assertTrue(_is_email_configured("config.email_backends.BrevoAPIEmailBackend", "xkeysib-1", "", ""))
        self.assertFalse(_is_email_configured("config.email_backends.ResendAPIEmailBackend", "k", "", ""))
        self.assertTrue(_is_email_configured("config.email_backends.ResendAPIEmailBackend", "", "re_1", ""))
        self.assertFalse(_is_email_configured("django.core.mail.backends.smtp.EmailBackend", "", "", ""))
        self.assertTrue(_is_email_configured("django.core.mail.backends.smtp.EmailBackend", "", "", "smtp.example.com"))


class PasswordResetResilienceTests(TestCase):
    @override_settings(
        EMAIL_BACKEND="config.email_backends.BrevoAPIEmailBackend",
        BREVO_API_KEY="xkeysib-test-token",
        EMAIL_RESET_CONFIGURED=True,
    )
    def test_password_reset_handles_api_failure_without_500_or_enumeration(self):
        User = get_user_model()
        User.objects.create_user("member@example.com", "member@example.com", "Strong-Pass-99")
        with patch(
            "config.email_backends.urllib.request.urlopen",
            side_effect=urllib.error.URLError("upstream down"),
        ):
            res = self.client.post(reverse("password_reset"), {"email": "member@example.com"})
        self.assertEqual(res.status_code, 302)
        self.assertEqual(res["Location"], reverse("password_reset_done"))

    @override_settings(EMAIL_RESET_CONFIGURED=True)
    def test_password_reset_renders_rate_limit_non_field_error(self):
        with patch("seekers.views.allow_rate", return_value=False):
            res = self.client.post(reverse("password_reset"), {"email": "member@example.com"})
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'role="alert"', html=False)
        self.assertContains(res, "errorlist nonfield", html=False)
