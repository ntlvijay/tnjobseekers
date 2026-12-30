"""Track 4 Security, Resilience & Edge-Case Tests for VelaiPechu."""

from __future__ import annotations

import json
import time
from datetime import date
from decimal import Decimal, InvalidOperation
from unittest.mock import MagicMock, patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.db import DatabaseError
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse

from moderation.cache import (
    ACTIVE_PHRASES_CACHE_KEY,
    get_active_blocked_phrases,
)
from moderation.denylist import denied_hosts_in_text, host_is_denied, validate_company_url
from moderation.models import BlockedPhrase
from moderation.ratelimit import allow_rate
from pages.ctc import estimate_annual_ctc, format_inr, parse_money
from pages.language import safe_next
from pages.notice_buyout import estimate_notice_buyout
from pages.pf_calculator import estimate_pf_withdrawal
from pages.scam_check import analyze_message
from pages.settlement import estimate_settlement
from seekers.google_auth import GoogleAuthError, _safe_redirect, verify_google_id_token
from seekers.models import Comment, JobRequest, LayoffStory, StoryComment, StoryReaction
from seekers.privacy import phone_hits, redact_phones


def _make_user(email: str, name: str = "Kavya", **extra) -> User:
    return User.objects.create_user(email, email, "StrongPass-99!", first_name=name, **extra)


class OpenRedirectAndCookieSecurityTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_safe_next_blocks_external_protocol_backslash_and_control_chars(self):
        req = self.factory.get("/", HTTP_HOST="velaipechu.com")
        bad_targets = [
            "",
            None,
            123,
            "https://evil.example/steal",
            "http://velaipechu.com/requests/",
            "//evil.example/path",
            "///evil.example/path",
            "/\\evil.example/",
            "/requests/\\evil",
            "/requests/\r\nSet-Cookie: bad=1",
            "/requests/\x00evil",
            "javascript:alert(1)",
        ]
        for candidate in bad_targets:
            with self.subTest(candidate=candidate):
                self.assertEqual(safe_next(candidate, req), "/")

        self.assertEqual(safe_next("/requests/?district=chennai", req), "/requests/?district=chennai")
        self.assertEqual(safe_next("/layoff/stories/", req), "/layoff/stories/")

    def test_context_processor_sanitizes_untrusted_google_next_url(self):
        with override_settings(GOOGLE_CLIENT_ID="test-client.apps.googleusercontent.com"):
            evil = self.client.get(reverse("login"), {"next": "https://evil.example/phish"})
            self.assertEqual(evil.status_code, 200)
            self.assertEqual(evil.context["google_next_url"], "")
            self.assertContains(evil, 'data-next=""')

            loop = self.client.get(reverse("login"), {"next": "/accounts/logout/"})
            self.assertEqual(loop.context["google_next_url"], "")

            good = self.client.get(reverse("login"), {"next": "/requests/new/"})
            self.assertEqual(good.context["google_next_url"], "/requests/new/")
            self.assertContains(good, 'data-next="/requests/new/"')

    def test_language_cookie_sets_secure_flag_on_https(self):
        res_http = self.client.get("/?lang=ta")
        self.assertEqual(res_http.cookies["tn_lang"].value, "ta")
        self.assertFalse(res_http.cookies["tn_lang"]["secure"])

        res_https = self.client.get("/?lang=ta", secure=True)
        self.assertEqual(res_https.cookies["tn_lang"].value, "ta")
        self.assertTrue(res_https.cookies["tn_lang"]["secure"])


@override_settings(GOOGLE_CLIENT_ID="client-123.apps.googleusercontent.com")
class GoogleAuthSecurityTests(TestCase):
    def setUp(self):
        cache.clear()
        self.factory = RequestFactory()

    def _mock_tokeninfo(self, payload: dict, status: int = 200):
        resp = MagicMock()
        resp.status = status
        resp.read.return_value = json.dumps(payload).encode("utf-8")
        cm = MagicMock()
        cm.__enter__.return_value = resp
        cm.__exit__.return_value = False
        return cm

    def test_verify_google_id_token_valid_and_rejections(self):
        valid_payload = {
            "aud": "client-123.apps.googleusercontent.com",
            "iss": "https://accounts.google.com",
            "sub": "10987654321",
            "email": "Arun@Example.com",
            "email_verified": "true",
            "given_name": "Arun",
            "exp": str(int(time.time()) + 300),
        }
        with patch("seekers.google_auth.urllib.request.urlopen", return_value=self._mock_tokeninfo(valid_payload)):
            profile = verify_google_id_token("aaa.bbb.ccc", "client-123.apps.googleusercontent.com")
        self.assertEqual(profile["email"], "arun@example.com")
        self.assertEqual(profile["name"], "Arun")
        self.assertEqual(profile["sub"], "10987654321")

        # Missing sub must fail
        no_sub = dict(valid_payload, sub="")
        with patch("seekers.google_auth.urllib.request.urlopen", return_value=self._mock_tokeninfo(no_sub)):
            with self.assertRaises(GoogleAuthError):
                verify_google_id_token("aaa.bbb.ccc", "client-123.apps.googleusercontent.com")

        # Wrong audience must fail
        wrong_aud = dict(valid_payload, aud="other-client.apps.googleusercontent.com")
        with patch("seekers.google_auth.urllib.request.urlopen", return_value=self._mock_tokeninfo(wrong_aud)):
            with self.assertRaises(GoogleAuthError):
                verify_google_id_token("aaa.bbb.ccc", "client-123.apps.googleusercontent.com")

        # Unverified email must fail
        unverified = dict(valid_payload, email_verified="false")
        with patch("seekers.google_auth.urllib.request.urlopen", return_value=self._mock_tokeninfo(unverified)):
            with self.assertRaises(GoogleAuthError):
                verify_google_id_token("aaa.bbb.ccc", "client-123.apps.googleusercontent.com")

        # Expired token must fail
        expired = dict(valid_payload, exp=str(int(time.time()) - 10))
        with patch("seekers.google_auth.urllib.request.urlopen", return_value=self._mock_tokeninfo(expired)):
            with self.assertRaises(GoogleAuthError):
                verify_google_id_token("aaa.bbb.ccc", "client-123.apps.googleusercontent.com")

        # Wrong issuer must fail
        wrong_iss = dict(valid_payload, iss="https://evil.example")
        with patch("seekers.google_auth.urllib.request.urlopen", return_value=self._mock_tokeninfo(wrong_iss)):
            with self.assertRaises(GoogleAuthError):
                verify_google_id_token("aaa.bbb.ccc", "client-123.apps.googleusercontent.com")

    def test_google_sign_in_non_string_json_fields_return_400_not_500(self):
        res = self.client.post(
            reverse("google-login"),
            data=json.dumps({"credential": 12345, "next": ["bad"]}),
            content_type="application/json",
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(res.status_code, 400)
        self.assertFalse(res.json()["ok"])
        self.assertEqual(res["X-Robots-Tag"], "noindex, nofollow")

    def test_google_sign_in_blocks_staff_and_inactive_accounts(self):
        _make_user("staff@example.com", "Admin", is_staff=True)
        _make_user("inactive@example.com", "Off", is_active=False)

        for email in ("staff@example.com", "inactive@example.com"):
            with patch(
                "seekers.google_auth.verify_google_id_token",
                return_value={"email": email, "name": "Test", "sub": "sub-1"},
            ):
                res = self.client.post(
                    reverse("google-login"),
                    data=json.dumps({"credential": "a.b.c"}),
                    content_type="application/json",
                    HTTP_ACCEPT="application/json",
                )
            self.assertEqual(res.status_code, 403)
            self.assertNotIn("_auth_user_id", self.client.session)

    def test_google_sign_in_safe_redirect_rejects_external_and_admin_paths(self):
        req = self.factory.post("/accounts/google/", HTTP_HOST="velaipechu.com")
        self.assertEqual(_safe_redirect(req, "https://evil.example/"), "/requests/")
        self.assertEqual(_safe_redirect(req, "//evil.example/"), "/requests/")
        self.assertEqual(_safe_redirect(req, "/accounts/login/"), "/requests/")
        self.assertEqual(_safe_redirect(req, "/admin/"), "/requests/")
        self.assertEqual(_safe_redirect(req, "/requests/\r\nX: 1"), "/requests/")
        self.assertEqual(_safe_redirect(req, "/layoff/stories/"), "/layoff/stories/")

    def test_google_sign_in_handles_database_error_gracefully(self):
        with patch(
            "seekers.google_auth.verify_google_id_token",
            return_value={"email": "dbdown@example.com", "name": "Priya", "sub": "sub-db"},
        ), patch("seekers.google_auth._get_or_create_google_user", side_effect=DatabaseError("db down")):
            res = self.client.post(
                reverse("google-login"),
                data=json.dumps({"credential": "a.b.c"}),
                content_type="application/json",
                HTTP_ACCEPT="application/json",
            )
        self.assertEqual(res.status_code, 503)
        self.assertFalse(res.json()["ok"])

    @patch.dict("moderation.ratelimit.LIMITS", {"google_auth": (1, 600)})
    def test_google_sign_in_rate_limit_includes_retry_after(self):
        with patch("seekers.google_auth.verify_google_id_token", side_effect=GoogleAuthError("bad")):
            first = self.client.post(
                reverse("google-login"),
                data=json.dumps({"credential": "a.b.c"}),
                content_type="application/json",
                HTTP_ACCEPT="application/json",
            )
            self.assertEqual(first.status_code, 400)
            second = self.client.post(
                reverse("google-login"),
                data=json.dumps({"credential": "a.b.c"}),
                content_type="application/json",
                HTTP_ACCEPT="application/json",
            )
        self.assertEqual(second.status_code, 429)
        self.assertEqual(second["Retry-After"], "60")

    def test_google_csrf_endpoint_headers(self):
        res = self.client.get(reverse("google-csrf"))
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json()["csrfToken"])
        self.assertEqual(res["X-Robots-Tag"], "noindex, nofollow")


class RegistrationAndRateLimitSecurityTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_register_rejects_duplicate_email_even_when_username_differs(self):
        User.objects.create_user(
            username="alt-google-username-1234",
            email="duplicate@example.com",
            password="StrongPass-99!",
            first_name="Meena",
        )
        res = self.client.post(
            reverse("register"),
            {
                "name": "Meena Two",
                "email": "DUPLICATE@example.com",
                "password1": "StrongPass-99!",
                "password2": "StrongPass-99!",
            },
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(User.objects.filter(email__iexact="duplicate@example.com").count(), 1)

    def test_register_ignores_accounts_and_admin_next_redirects(self):
        res = self.client.post(
            f"{reverse('register')}?next=/accounts/logout/",
            {
                "name": "Divya",
                "email": "divya-reg@example.com",
                "password1": "StrongPass-99!",
                "password2": "StrongPass-99!",
            },
        )
        self.assertRedirects(res, reverse("seekers:create"))

    @patch.dict("moderation.ratelimit.LIMITS", {"admin_login": (1, 900)})
    def test_admin_login_rate_limit_headers(self):
        extra = {"REMOTE_ADDR": "203.0.113.77"}
        first = self.client.post("/admin/login/", {"username": "x", "password": "y"}, **extra)
        self.assertNotEqual(first.status_code, 429)
        second = self.client.post("/admin/login/", {"username": "x", "password": "y"}, **extra)
        self.assertEqual(second.status_code, 429)
        self.assertEqual(second["Retry-After"], "60")
        self.assertEqual(second["Cache-Control"], "no-store")
        self.assertEqual(second["X-Robots-Tag"], "noindex, nofollow")

    @patch.dict("moderation.ratelimit.LIMITS", {"react": (1, 60)})
    def test_authenticated_react_rate_limit_is_per_user_not_shared_ip(self):
        u1 = _make_user("nat1@example.com", "U1")
        u2 = _make_user("nat2@example.com", "U2")
        factory = RequestFactory()
        req1 = factory.post("/", REMOTE_ADDR="198.51.100.55")
        req1.user = u1
        req2 = factory.post("/", REMOTE_ADDR="198.51.100.55")
        req2.user = u2
        self.assertTrue(allow_rate(req1, "react"))
        self.assertFalse(allow_rate(req1, "react"))
        # Second user on same CGNAT IP still gets their own quota.
        self.assertTrue(allow_rate(req2, "react"))


class PrivacyAndDenylistSecurityTests(TestCase):
    def test_phone_redaction_catches_parenthesized_prefix_and_unicode_dashes(self):
        samples = [
            "Call (+91) 98765-43210 for shift",
            "Reach (91) 98765 43210 anytime",
            "Contact 98765\u201343210 today",
            "WhatsApp 09876543210",
        ]
        for text in samples:
            with self.subTest(text=text):
                self.assertTrue(phone_hits(text))
                self.assertIn("[phone hidden]", redact_phones(text))

        # Should not false-positive on salary/CTC figures or years.
        safe_texts = [
            "CTC is 12,00,000 per year in 2026.",
            "PF wage ceiling is Rs 25,000 effective Sept 2026.",
            "Order ID 987654321012 is 12 digits.",
        ]
        for text in safe_texts:
            with self.subTest(text=text):
                self.assertEqual(phone_hits(text), [])

    def test_denylist_blocks_subdomains_and_goo_gl_without_false_positives(self):
        self.assertTrue(denied_hosts_in_text("Join https://chat.whatsapp.com/InviteCode123"))
        self.assertTrue(denied_hosts_in_text("Open web.whatsapp.com for HR"))
        self.assertTrue(denied_hosts_in_text("Apply at https://goo.gl/fake123"))
        self.assertEqual(denied_hosts_in_text("Read item.me and notwhatsapp.com for notes."), [])
        self.assertTrue(host_is_denied("goo.gl"))
        with self.assertRaises(ValueError):
            validate_company_url("https://chat.whatsapp.com/abc")
        with self.assertRaises(ValueError):
            validate_company_url("http://careers.example.com/jobs")


class CommunityResilienceAndStorySecurityTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = _make_user("story-author@example.com", "Surya")
        self.other = _make_user("story-reader@example.com", "Nila")
        self.story = LayoffStory.objects.create(
            author=self.user,
            title="Laid off from Chennai IT firm after 4 years",
            sector=LayoffStory.Sector.IT,
            district="chennai",
            stage=LayoffStory.Stage.RECENT,
            company_or_sector="Mid-size SaaS",
            body="Sharing my timeline and how I checked notice pay and PF rules without panic.",
        )

    def test_story_comment_does_not_leak_internal_database_errors(self):
        self.client.force_login(self.other)
        with patch("seekers.models.StoryComment.save", side_effect=DatabaseError("FATAL: secret_db_internal_msg")):
            res = self.client.post(
                self.story.get_absolute_url(),
                {"body": "Stay strong, wishing you a smooth recovery!"},
            )
        self.assertEqual(res.status_code, 200)
        self.assertNotContains(res, "secret_db_internal_msg")
        self.assertContains(res, "Could not post your comment right now")

    def test_story_nested_reply_collapses_to_top_level_parent(self):
        top = StoryComment.objects.create(story=self.story, author=self.user, body="Thank you all for the advice.")
        child = StoryComment.objects.create(
            story=self.story,
            author=self.other,
            parent=top,
            body="Check your relieving letter date carefully.",
        )
        self.client.force_login(self.user)
        res = self.client.post(
            self.story.get_absolute_url(),
            {"body": "Will check it today, thanks!", "parent": child.pk},
        )
        self.assertEqual(res.status_code, 302)
        grandchild = StoryComment.objects.get(body="Will check it today, thanks!")
        self.assertEqual(grandchild.parent_id, top.pk)

    @patch.dict("moderation.ratelimit.LIMITS", {"story_react": (1, 60)})
    def test_story_react_handles_rate_limit_html_and_json_cleanly(self):
        self.client.force_login(self.other)
        url = reverse("stories:react", args=[self.story.slug])
        first = self.client.post(url, {"emoji": "❤"})
        self.assertEqual(first.status_code, 302)
        self.assertTrue(StoryReaction.objects.filter(story=self.story, user=self.other, emoji="❤️").exists())

        # Second call hits rate limit: HTML client redirects cleanly with message, JSON gets 429 + Retry-After.
        html_limited = self.client.post(url, {"emoji": "🤝"})
        self.assertEqual(html_limited.status_code, 302)
        json_limited = self.client.post(url, {"emoji": "🤝"}, HTTP_ACCEPT="application/json")
        self.assertEqual(json_limited.status_code, 429)
        self.assertEqual(json_limited["Retry-After"], "60")
        self.assertEqual(json_limited["X-Robots-Tag"], "noindex, follow")

    def test_request_list_and_story_list_survive_database_error(self):
        with patch("seekers.views.JobRequest.objects.select_related", side_effect=DatabaseError("db blip")):
            req_res = self.client.get(reverse("seekers:list"))
        self.assertEqual(req_res.status_code, 200)

        with patch("seekers.story_views.LayoffStory.objects.select_related", side_effect=DatabaseError("db blip")):
            story_res = self.client.get(reverse("stories:list"))
        self.assertEqual(story_res.status_code, 200)

    def test_scam_check_survives_database_error_and_still_flags_heuristics(self):
        cache.clear()
        with patch("moderation.models.BlockedPhrase.objects.filter", side_effect=DatabaseError("db blip")):
            result = analyze_message("Pay Rs 999 refundable fee via GPay and join https://chat.whatsapp.com/abc")
        self.assertIsNotNone(result)
        self.assertEqual(result["level"], "high")
        self.assertGreaterEqual(result["flag_count"], 2)
        self.assertIsNone(cache.get(ACTIVE_PHRASES_CACHE_KEY))


class HealthAndPingEndpointTests(TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_ping_returns_200_no_store_and_noindex(self):
        res = self.client.get("/ping/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.content, b"ok")
        self.assertEqual(res["Cache-Control"], "no-store")
        self.assertEqual(res["X-Robots-Tag"], "noindex, nofollow")

    def test_health_returns_200_and_503_on_db_error(self):
        ok = self.client.get("/health/")
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.content, b"ok")

        with patch("django.db.connection.cursor", side_effect=DatabaseError("down")):
            fail = self.client.get("/health/")
        self.assertEqual(fail.status_code, 503)
        self.assertEqual(fail.content, b"db")


class CacheInvalidationSignalTests(TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_job_request_and_comment_signals_bump_versions_and_clear_circuit_breaker(self):
        user = _make_user("sig-jr@example.com", "Kiran")
        cache.set("vp:db_down", True, 30)
        cache.set("vp:district_counts", {"chennai": 1}, 60)

        post = JobRequest.objects.create(
            author=user,
            title="Support executive in Tiruchirappalli",
            district="tiruchirappalli",
            category="it",
            description="Three years Tally and GST experience in Tiruchirappalli.",
        )
        self.assertIsNone(cache.get("vp:db_down"))
        self.assertIsNone(cache.get("vp:district_counts"))
        jr_v1 = cache.get("vp:jr_ver")
        self.assertIsNotNone(jr_v1)
        self.assertGreaterEqual(jr_v1, 2)

        cache.set(f"vp:tver:{post.pk}", "cached-ver", 5)
        comment = Comment.objects.create(job_request=post, author=user, body="Available for day shift.")
        self.assertIsNone(cache.get(f"vp:tver:{post.pk}"))
        jr_v2 = cache.get("vp:jr_ver")
        self.assertGreater(jr_v2, jr_v1)

        comment.delete()
        jr_v3 = cache.get("vp:jr_ver")
        self.assertGreater(jr_v3, jr_v2)

        cache.set("vp:db_down", True, 30)
        post.delete()
        self.assertIsNone(cache.get("vp:db_down"))
        self.assertGreater(cache.get("vp:jr_ver"), jr_v3)

    def test_layoff_story_and_story_comment_signals_bump_story_ver_and_clear_db_down(self):
        user = _make_user("sig-story@example.com", "Ananya")
        cache.set("vp:db_down", True, 30)

        story = LayoffStory.objects.create(
            author=user,
            title="Moving forward after IT restructuring in Coimbatore",
            sector=LayoffStory.Sector.IT,
            district="coimbatore",
            stage=LayoffStory.Stage.BOUNCED_BACK,
            body="Got a new role within 6 weeks by sharing my project portfolio directly.",
        )
        self.assertIsNone(cache.get("vp:db_down"))
        st_v1 = cache.get("vp:story_ver")
        self.assertIsNotNone(st_v1)
        self.assertGreaterEqual(st_v1, 2)

        comment = StoryComment.objects.create(story=story, author=user, body="Happy to answer questions.")
        st_v2 = cache.get("vp:story_ver")
        self.assertGreater(st_v2, st_v1)

        comment.delete()
        st_v3 = cache.get("vp:story_ver")
        self.assertGreater(st_v3, st_v2)

        cache.set("vp:db_down", True, 30)
        story.delete()
        self.assertIsNone(cache.get("vp:db_down"))
        self.assertGreater(cache.get("vp:story_ver"), st_v3)


class CalculatorEdgeCaseTests(TestCase):
    def test_parse_money_and_ctc_reject_non_finite_and_apply_2026_ceiling(self):
        for bad in ("NaN", "Infinity", "-Infinity", "sNaN"):
            with self.subTest(bad=bad):
                with self.assertRaises(InvalidOperation):
                    parse_money(bad)
        for bad_dec in (Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")):
            with self.assertRaises(ValueError):
                estimate_annual_ctc(bad_dec)

        # Sept 2026 S.O. 5109(E): Rs 25,000 EPFO wage ceiling -> Rs 3,000 employee PF at 12%.
        high = estimate_annual_ctc(Decimal("1800000"))
        self.assertEqual(high["basic_guess"], Decimal("25000"))
        self.assertEqual(high["employee_pf"], Decimal("3000"))
        # Below ceiling: 50% Basic under Code on Wages.
        mid = estimate_annual_ctc(Decimal("480000"))
        self.assertEqual(mid["monthly_fixed"], Decimal("40000"))
        self.assertEqual(mid["basic_guess"], Decimal("20000"))
        self.assertEqual(mid["employee_pf"], Decimal("2400"))
        self.assertEqual(format_inr(Decimal("12500000")), "1,25,00,000")
        self.assertEqual(format_inr(Decimal("-12500")), "-12,500")

    def test_settlement_edge_cases_gratuity_rules_and_bar_sum_invariant(self):
        for bad_dec in (Decimal("NaN"), Decimal("Infinity")):
            with self.assertRaises(ValueError):
                estimate_settlement(bad_dec)

        # Fixed-term >= 1 yr eligible (Social Security Code Sec 53); regular < 4.6 yr ineligible.
        ft = estimate_settlement(Decimal("60000"), years=Decimal("1.6"), fixed_term=True)
        self.assertTrue(ft["gratuity_eligible"])
        self.assertFalse(ft["near_gratuity_cliff"])

        reg_cliff = estimate_settlement(Decimal("60000"), years=Decimal("4.3"), fixed_term=False)
        self.assertFalse(reg_cliff["gratuity_eligible"])
        self.assertTrue(reg_cliff["near_gratuity_cliff"])

        # Gratuity cap at Rs 20,00,000.
        capped = estimate_settlement(Decimal("1000000"), monthly_basic=Decimal("600000"), years=Decimal("15"))
        self.assertTrue(capped["gratuity_capped"])
        self.assertEqual(capped["gratuity"], "20,00,000")

        # Breakdown bar percentages must always sum to 100 even when two components round up.
        bar = estimate_settlement(
            Decimal("100000"),
            monthly_basic=Decimal("50000"),
            years=Decimal("0"),
            notice_days=Decimal("15"),
            leave_days=Decimal("30"),
            monthly_expenses=Decimal("40000"),
            savings=Decimal("20000"),
            lang="ta",
            today=date(2026, 10, 1),
        )
        self.assertEqual(bar["pct_notice"] + bar["pct_leave"] + bar["pct_gratuity"], 100)
        self.assertIsNotNone(bar["runway"])
        self.assertEqual(bar["runway"]["level"], "caution")

    def test_pf_calculator_2026_rules_and_tds_matrix(self):
        with self.assertRaises(ValueError):
            estimate_pf_withdrawal(pf_balance=Decimal("NaN"), service_years=Decimal("3"))

        # < 1 month unemployed: wait
        wait = estimate_pf_withdrawal(pf_balance=Decimal("200000"), service_years=Decimal("3"), unemployed_months=0)
        self.assertEqual(wait["claim_type"], "wait")
        self.assertEqual(wait["gross_withdrawal_raw"], 0)
        self.assertEqual(wait["tds_rate"], 0)

        # 1-11 months unemployed under EPF Scheme 2026: Form 31 75% advance, 25% retained.
        adv = estimate_pf_withdrawal(
            pf_balance=Decimal("200000"), service_years=Decimal("3"), unemployed_months=1, pan_linked=True
        )
        self.assertEqual(adv["claim_type"], "form31")
        self.assertEqual(adv["gross_withdrawal_raw"], 150000)
        self.assertEqual(adv["remaining_balance"], "50,000")
        self.assertEqual(adv["tds_rate"], 10)
        self.assertTrue(adv["eps_10c_note"])

        # No PAN -> 20% TDS (Finance Act 2023 Sec 192A).
        no_pan = estimate_pf_withdrawal(
            pf_balance=Decimal("200000"), service_years=Decimal("2"), unemployed_months=12, pan_linked=False
        )
        self.assertEqual(no_pan["claim_type"], "form19")
        self.assertEqual(no_pan["tds_rate"], 20)
        self.assertEqual(no_pan["tds_reason"], "no_pan_20")

        # >= 5 years continuous service -> 0% TDS.
        exempt = estimate_pf_withdrawal(
            pf_balance=Decimal("500000"), service_years=Decimal("5"), unemployed_months=12, pan_linked=False
        )
        self.assertTrue(exempt["five_year_exempt"])
        self.assertEqual(exempt["tds_rate"], 0)
        self.assertEqual(exempt["tds_reason"], "five_years")

        # PAN + Form 15G -> 0% TDS; <= 50k -> 0% TDS.
        f15g = estimate_pf_withdrawal(
            pf_balance=Decimal("100000"),
            service_years=Decimal("2"),
            unemployed_months=12,
            pan_linked=True,
            form_15g=True,
        )
        self.assertEqual(f15g["tds_rate"], 0)
        self.assertEqual(f15g["tds_reason"], "form_15g")

        small = estimate_pf_withdrawal(
            pf_balance=Decimal("40000"), service_years=Decimal("2"), unemployed_months=12, pan_linked=False
        )
        self.assertEqual(small["tds_rate"], 0)
        self.assertEqual(small["tds_reason"], "under_50k")

    def test_notice_buyout_edge_cases(self):
        with self.assertRaises(ValueError):
            estimate_notice_buyout(monthly_gross=Decimal("Infinity"))
        with self.assertRaises(ValueError):
            estimate_notice_buyout(
                monthly_gross=Decimal("90000"),
                contract_days=Decimal("60"),
                served_days=Decimal("90"),
            )

        res = estimate_notice_buyout(
            monthly_gross=Decimal("90000"),
            monthly_basic=Decimal("45000"),
            contract_days=Decimal("90"),
            served_days=Decimal("30"),
            calc_basis="basic",
            divisor=30,
        )
        self.assertEqual(res["shortfall_days"], 60)
        self.assertEqual(res["selected_buyout_raw"], 90000)
        self.assertEqual(res["gross_buyout"], "1,80,000")
        self.assertEqual(res["difference"], "90,000")

        full = estimate_notice_buyout(
            monthly_gross=Decimal("90000"),
            contract_days=Decimal("60"),
            served_days=Decimal("60"),
            divisor=26,
        )
        self.assertEqual(full["shortfall_days"], 0)
        self.assertEqual(full["selected_buyout_raw"], 0)


class StoryModerationAuthorizationAndFeedTests(TestCase):
    def setUp(self):
        cache.clear()
        self.owner = _make_user("owner-authz@example.com", "SecretOwnerName")
        self.stranger = _make_user("stranger-authz@example.com", "Stranger")

    def test_anonymous_story_never_leaks_author_name_or_email(self):
        story = LayoffStory.objects.create(
            author=self.owner,
            title="Anonymous PIP experience at an IT firm in Chennai",
            sector=LayoffStory.Sector.IT,
            district="chennai",
            stage=LayoffStory.Stage.NOTICE,
            body="Sharing my timeline anonymously so peers know their 2-day final pay rights.",
            is_anonymous=True,
        )
        page = self.client.get(story.get_absolute_url())
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Anonymous Member")
        self.assertNotContains(page, "SecretOwnerName")
        self.assertNotContains(page, "owner-authz@example.com")

    def test_other_user_cannot_edit_or_delete_someone_elses_post_story_or_comment(self):
        post = JobRequest.objects.create(
            author=self.owner,
            title="Java developer in Chennai",
            district="chennai",
            category="it",
            description="Four years backend experience in Chennai.",
        )
        comment = Comment.objects.create(job_request=post, author=self.owner, body="Open to hybrid roles.")
        story = LayoffStory.objects.create(
            author=self.owner,
            title="Bouncing back after a Chennai startup layoff",
            sector=LayoffStory.Sector.STARTUP,
            district="chennai",
            stage=LayoffStory.Stage.BOUNCED_BACK,
            body="Focused on referrals and landed a better engineering role in five weeks.",
        )
        scomment = StoryComment.objects.create(story=story, author=self.owner, body="Happy to help.")

        self.client.force_login(self.stranger)
        for url in (
            reverse("seekers:edit", args=[post.slug]),
            reverse("seekers:delete", args=[post.slug]),
            reverse("seekers:comment-delete", args=[comment.pk]),
            reverse("stories:edit", args=[story.slug]),
            reverse("stories:delete", args=[story.slug]),
            reverse("stories:comment-delete", args=[scomment.pk]),
        ):
            with self.subTest(url=url):
                self.assertEqual(self.client.post(url, {}).status_code, 404)

        self.assertTrue(JobRequest.objects.filter(pk=post.pk).exists())
        self.assertTrue(Comment.objects.filter(pk=comment.pk).exists())
        self.assertTrue(LayoffStory.objects.filter(pk=story.pk).exists())
        self.assertTrue(StoryComment.objects.filter(pk=scomment.pk).exists())

    def test_story_and_story_comment_block_phone_numbers_and_chat_links(self):
        self.client.force_login(self.owner)
        before = LayoffStory.objects.count()
        res = self.client.post(
            reverse("stories:create"),
            {
                "title": "My layoff experience in Chennai IT park",
                "sector": LayoffStory.Sector.IT,
                "district": "chennai",
                "stage": LayoffStory.Stage.RECENT,
                "company_or_sector": "IT Services",
                "body": "Join https://chat.whatsapp.com/Abc123 or call (+91) 98765-43210 for details.",
            },
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(LayoffStory.objects.count(), before)
        self.assertEqual(LayoffStory.objects.filter(author=self.owner).count(), 0)

    def test_rss_feed_survives_database_error(self):
        with patch("pages.feeds.JobRequest.objects.select_related", side_effect=DatabaseError("db down")):
            res = self.client.get("/feed.xml")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"<rss", res.content)


class BlockedPhraseCacheAndOrmTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = _make_user("orm-owner@example.com", "Prakash")
        self.other = _make_user("orm-peer@example.com", "Deepa")

    def tearDown(self):
        cache.clear()

    def test_blocked_phrases_cache_serves_zero_db_queries_and_invalidates_on_write(self):
        # First call populates cache (1 query).
        with self.assertNumQueries(1):
            rows = get_active_blocked_phrases()
        self.assertIsNotNone(cache.get(ACTIVE_PHRASES_CACHE_KEY))

        # Warm cache: scam check and repeated lookups do 0 DB queries.
        with self.assertNumQueries(0):
            self.assertEqual(get_active_blocked_phrases(), rows)
            res = analyze_message("Normal interview invite at careers.example.com")
            self.assertEqual(res["level"], "low")

        # Creating a BlockedPhrase invalidates the cache immediately.
        created = BlockedPhrase.objects.create(
            phrase="sprint2-secret-scam-token",
            severity=BlockedPhrase.Severity.BLOCK,
            is_active=True,
        )
        self.assertIsNone(cache.get(ACTIVE_PHRASES_CACHE_KEY))
        flagged = analyze_message("Please confirm sprint2-secret-scam-token now")
        self.assertEqual(flagged["level"], "high")

        # Deleting invalidates again.
        created.delete()
        self.assertIsNone(cache.get(ACTIVE_PHRASES_CACHE_KEY))
        after = analyze_message("Please confirm sprint2-secret-scam-token now")
        self.assertEqual(after["level"], "low")

    def test_request_detail_json_comment_and_db_error_resilience(self):
        post = JobRequest.objects.create(
            author=self.user,
            title="Python engineer in Chennai",
            district="chennai",
            category="it",
            description="Five years Django experience in Chennai.",
        )
        self.client.force_login(self.other)
        ok = self.client.post(
            post.get_absolute_url(),
            {"body": "Our team in OMR is hiring backend engineers."},
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(ok.status_code, 200)
        payload = ok.json()
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["comment"]["body"], "Our team in OMR is hiring backend engineers.")
        self.assertEqual(len(payload["thread"]["comments"]), 1)

        with patch("seekers.models.Comment.save", side_effect=DatabaseError("db down")):
            fail = self.client.post(
                post.get_absolute_url(),
                {"body": "Second reply during outage."},
                HTTP_ACCEPT="application/json",
            )
        self.assertEqual(fail.status_code, 503)
        self.assertEqual(fail["Retry-After"], "30")

    def test_thread_snapshot_db_error_and_oversized_typing_json(self):
        post = JobRequest.objects.create(
            author=self.user,
            title="Support lead in Madurai",
            district="madurai",
            category="bpo",
            description="Day shift customer support lead.",
        )
        with patch("seekers.views.thread_version", side_effect=DatabaseError("db down")):
            snap = self.client.get(reverse("seekers:thread", args=[post.slug]))
        self.assertEqual(snap.status_code, 503)
        self.assertEqual(snap["Retry-After"], "30")
        self.assertEqual(snap.json()["error"], "unavailable")

        self.client.force_login(self.user)
        big = self.client.post(
            reverse("seekers:typing", args=[post.slug]),
            data=json.dumps({"typing": True, "pad": "x" * 5000}),
            content_type="application/json",
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(big.status_code, 400)
        self.assertEqual(big.json()["error"], "json")

    def test_detail_pages_emit_clean_graph_ld_and_story_react_json(self):
        post = JobRequest.objects.create(
            author=self.user,
            title="QA tester in Coimbatore",
            district="coimbatore",
            category="it",
            description="Manual and automation testing experience.",
        )
        story = LayoffStory.objects.create(
            author=self.user,
            title="Navigating notice period after IT layoff in Coimbatore",
            sector=LayoffStory.Sector.IT,
            district="coimbatore",
            stage=LayoffStory.Stage.RECENT,
            body="Sharing exact steps I used to verify my final pay and EPFO transfer.",
        )
        for url in (post.get_absolute_url(), story.get_absolute_url(), reverse("stories:list")):
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200)
            ld = json.loads(res.context["page_ld"])
            self.assertEqual(ld["@context"], "https://schema.org")
            for node in ld["@graph"]:
                self.assertNotIn("@context", node)

        self.client.force_login(self.other)
        react = self.client.post(
            reverse("stories:react", args=[story.slug]),
            {"emoji": "🤝"},
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(react.status_code, 200)
        self.assertTrue(react.json()["ok"])
        self.assertEqual(react.json()["reactions"][0]["count"], 1)

    def test_guard_blocks_403_business_standard_domain(self):
        from tools.guard import BLOCKED_SOURCE_DOMAINS

        self.assertTrue(
            any(pat.search("https://www.business-standard.com/technology/x") for _lbl, pat in BLOCKED_SOURCE_DOMAINS)
        )

    def test_comment_react_rejects_non_string_json_emoji_and_handles_db_error(self):
        post = JobRequest.objects.create(
            author=self.user,
            title="Accountant in Salem",
            district="salem",
            category="shop",
            description="Experienced in billing and GST filings.",
        )
        comment = Comment.objects.create(job_request=post, author=self.other, body="We have an opening nearby.")
        self.client.force_login(self.user)
        url = reverse("seekers:comment-react", args=[comment.pk])

        for bad_payload in ({"emoji": ["👍"]}, {"emoji": {"a": 1}}, {"emoji": 123}, {"emoji": None}):
            with self.subTest(bad_payload=bad_payload):
                res = self.client.post(
                    url,
                    data=json.dumps(bad_payload),
                    content_type="application/json",
                    HTTP_ACCEPT="application/json",
                )
                self.assertEqual(res.status_code, 400)
                self.assertEqual(res.json()["error"], "emoji")

        with patch("seekers.views.CommentReaction.objects.filter", side_effect=DatabaseError("db blip")):
            err = self.client.post(
                url,
                data=json.dumps({"emoji": "👍"}),
                content_type="application/json",
                HTTP_ACCEPT="application/json",
            )
        self.assertEqual(err.status_code, 503)
        self.assertEqual(err["Retry-After"], "30")

        with patch("seekers.views.ThreadTyping.objects.update_or_create", side_effect=DatabaseError("db blip")):
            typing_err = self.client.post(
                reverse("seekers:typing", args=[post.slug]),
                data=json.dumps({"typing": True}),
                content_type="application/json",
                HTTP_ACCEPT="application/json",
            )
        self.assertEqual(typing_err.status_code, 503)
        self.assertEqual(typing_err["Retry-After"], "30")

    def test_forms_mark_invalid_bound_fields_with_aria_invalid(self):
        # Unbound GET has no aria-invalid="true"
        get_about = self.client.get("/about/")
        self.assertNotContains(get_about, 'aria-invalid="true"')

        # Invalid FeedbackForm POST marks invalid fields with aria-invalid="true"
        bad_about = self.client.post("/about/", {"name": "", "email": "not-an-email", "body": "short"})
        self.assertEqual(bad_about.status_code, 200)
        self.assertContains(bad_about, 'aria-invalid="true"')

        # Invalid RegisterForm POST marks invalid email/password fields
        bad_reg = self.client.post(
            reverse("register"),
            {"name": "Anu", "email": "bad-email", "password1": "123", "password2": "456"},
        )
        self.assertEqual(bad_reg.status_code, 200)
        self.assertContains(bad_reg, 'aria-invalid="true"')

        # Invalid Story creation marks title/body with aria-invalid="true"
        self.client.force_login(self.user)
        bad_story = self.client.post(
            reverse("stories:create"),
            {"title": "short", "sector": "it", "district": "chennai", "stage": "recent", "body": "too short"},
        )
        self.assertEqual(bad_story.status_code, 200)
        self.assertContains(bad_story, 'aria-invalid="true"')

    def test_delete_confirm_pages_redact_phone_numbers(self):
        post = JobRequest.objects.create(
            author=self.user,
            title="Office clerk in Erode",
            district="erode",
            category="shop",
            description="Day shift clerk work in Erode.",
        )
        # Simulate legacy DB row containing a raw phone number before validation existed.
        JobRequest.objects.filter(pk=post.pk).update(title="Clerk call 9876543210")
        comment = Comment.objects.create(job_request=post, author=self.user, body="Original safe reply.")
        Comment.objects.filter(pk=comment.pk).update(body="Call me on (+91) 98765-43210")

        self.client.force_login(self.user)
        del_post = self.client.get(reverse("seekers:delete", args=[post.slug]))
        self.assertEqual(del_post.status_code, 200)
        self.assertNotContains(del_post, "9876543210")
        self.assertContains(del_post, "[phone hidden]")

        del_comment = self.client.get(reverse("seekers:comment-delete", args=[comment.pk]))
        self.assertEqual(del_comment.status_code, 200)
        self.assertNotContains(del_comment, "98765-43210")
        self.assertContains(del_comment, "[phone hidden]")

    def test_auth_and_mutation_forms_emit_no_cache_headers(self):
        reg = self.client.get(reverse("register"))
        self.assertEqual(reg.status_code, 200)
        self.assertIn("no-store", reg.get("Cache-Control", ""))

        self.client.force_login(self.user)
        for path in (reverse("seekers:create"), reverse("stories:create")):
            res = self.client.get(path)
            self.assertEqual(res.status_code, 200)
            self.assertIn("no-store", res.get("Cache-Control", ""))

    def test_validate_company_url_blocks_userinfo_and_control_chars(self):
        for bad in (
            "https://google.com@evil.example/jobs",
            "https://user:pass@careers.example.com/jobs",
            "https://careers.example.com/jobs\r\nX-Inject: 1",
            "https://careers.example.com/my jobs",
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    validate_company_url(bad)
        self.assertEqual(
            validate_company_url("https://careers.example.com/jobs"),
            "https://careers.example.com/jobs",
        )

    def test_story_react_handles_database_error_for_json_and_html(self):
        story = LayoffStory.objects.create(
            author=self.user,
            title="Handling sudden IT project ramp-down in Chennai",
            sector=LayoffStory.Sector.IT,
            district="chennai",
            stage=LayoffStory.Stage.RECENT,
            body="Documenting notice pay, PF transfer, and interview prep week by week.",
        )
        self.client.force_login(self.other)
        url = reverse("stories:react", args=[story.slug])
        with patch("seekers.story_views.StoryReaction.objects.filter", side_effect=DatabaseError("db down")):
            res_json = self.client.post(url, {"emoji": "🤝"}, HTTP_ACCEPT="application/json")
            res_html = self.client.post(url, {"emoji": "🤝"})
        self.assertEqual(res_json.status_code, 503)
        self.assertEqual(res_json["Retry-After"], "30")
        self.assertEqual(res_html.status_code, 302)

    def test_deploy_github_ignores_env_and_private_key_files(self):
        from pathlib import Path
        from tools.deploy_github import _is_ignored_file

        self.assertTrue(_is_ignored_file(Path(".env")))
        self.assertTrue(_is_ignored_file(Path(".env.production")))
        self.assertTrue(_is_ignored_file(Path(".env.local")))
        self.assertTrue(_is_ignored_file(Path("certs/server.pem")))
        self.assertTrue(_is_ignored_file(Path("private.key")))
        self.assertFalse(_is_ignored_file(Path(".env.example")))
        self.assertFalse(_is_ignored_file(Path("seekers/views.py")))
