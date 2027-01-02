"""Regression tests for the 8-pillar audit priority fixes (UX, SEO/AI, DM emails, Mark Hired, Perf)."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from seekers.models import DirectThread, JobRequest

ROOT = Path(settings.BASE_DIR)
LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.DOTALL)


def _ld_types(html: str) -> set[str]:
    found: set[str] = set()
    for block in LD_RE.findall(html):
        data = json.loads(block)
        for node in data.get("@graph") or [data]:
            if node.get("@type"):
                found.add(node["@type"])
    return found


class AuditPriorityFixesTests(TestCase):
    def setUp(self):
        cache.clear()
        self.seeker = User.objects.create_user("hired-s@example.com", "hired-s@example.com", "StrongPass-99!", first_name="Kavin")
        self.employer = User.objects.create_user("hired-e@example.com", "hired-e@example.com", "StrongPass-99!", first_name="Divya")

    def test_favicon_ico_and_llms_txt_return_200(self):
        ico = self.client.get("/favicon.ico", HTTP_HOST="velaipechu.com")
        self.assertEqual(ico.status_code, 200)
        self.assertEqual(ico["Content-Type"], "image/x-icon")
        self.assertGreater(len(ico.content), 200)

        llms = self.client.get("/llms.txt", HTTP_HOST="velaipechu.com")
        self.assertEqual(llms.status_code, 200)
        self.assertEqual(llms["Content-Type"], "text/plain; charset=utf-8")
        body = llms.content.decode("utf-8")
        self.assertIn("/tools/ctc/", body)
        self.assertIn("/layoff/settlement/", body)
        self.assertIn("/layoff/pf-calculator/", body)
        self.assertIn("/sitemap.xml", body)

    def test_enriched_schema_titles_news_thumbnails_and_hero_tools(self):
        home = self.client.get("/", HTTP_HOST="velaipechu.com")
        self.assertContains(home, "vp-hero-tools")
        self.assertContains(home, "ticker-short")
        self.assertContains(home, "ticker-full")

        layoff = self.client.get("/layoff/", HTTP_HOST="velaipechu.com")
        layoff_html = layoff.content.decode("utf-8")
        self.assertIn("India Layoff Rights, Settlement &amp; PF Tools", layoff_html)
        self.assertTrue({"CollectionPage", "BreadcrumbList", "FAQPage"}.issubset(_ld_types(layoff_html)))

        reqs = self.client.get("/requests/", HTTP_HOST="velaipechu.com")
        self.assertTrue({"CollectionPage", "BreadcrumbList"}.issubset(_ld_types(reqs.content.decode("utf-8"))))

        about = self.client.get("/about/", HTTP_HOST="velaipechu.com")
        self.assertTrue({"AboutPage", "ContactPage"}.issubset(_ld_types(about.content.decode("utf-8"))))

        news = self.client.get("/layoff/news/", HTTP_HOST="velaipechu.com")
        self.assertContains(news, "lo-news-thumb")
        self.assertContains(news, 'width="1200" height="630"')

    @override_settings(GOOGLE_CLIENT_ID="client-123.apps.googleusercontent.com")
    def test_google_one_tap_scoped_to_community_and_auth_routes_only(self):
        # Community/auth pages load GSI
        for url in ("/", "/requests/", "/layoff/stories/", "/accounts/login/"):
            res = self.client.get(url, HTTP_HOST="velaipechu.com")
            self.assertContains(res, "accounts.google.com/gsi/client", msg_prefix=url)

        # Passive SEO/calculator pages skip GSI so zero FedCM console errors or extra third-party scripts
        for url in ("/tools/ctc/", "/districts/", "/layoff/news/", "/about/"):
            res = self.client.get(url, HTTP_HOST="velaipechu.com")
            self.assertNotContains(res, "accounts.google.com/gsi/client", msg_prefix=url)

    def test_mark_as_hired_hides_dm_cta_and_rejects_new_requests(self):
        post = JobRequest.objects.create(
            author=self.seeker,
            title="Python Backend Developer in Chennai",
            district="chennai",
            category="it",
            description="Three years Django and Postgres experience in Chennai.",
        )

        # Stranger cannot toggle hired (404)
        self.client.force_login(self.employer)
        self.assertEqual(self.client.post(reverse("seekers:toggle-hired", args=[post.slug])).status_code, 404)

        # Author marks hired
        self.client.force_login(self.seeker)
        t1 = self.client.post(reverse("seekers:toggle-hired", args=[post.slug]))
        self.assertEqual(t1.status_code, 302)
        post.refresh_from_db()
        self.assertTrue(post.is_hired)

        # Public detail shows Hired chip and hides Send Message Request
        self.client.force_login(self.employer)
        det = self.client.get(post.get_absolute_url(), HTTP_HOST="velaipechu.com")
        self.assertContains(det, "chip--hired")
        self.assertNotContains(det, "Send Message Request")

        # Direct DM request against hired post redirects cleanly without creating thread
        dm_try = self.client.post(
            reverse("dm:start-post", args=[post.slug]),
            {"body": "Hello are you still looking for roles?"},
        )
        self.assertEqual(dm_try.status_code, 302)
        self.assertEqual(DirectThread.objects.count(), 0)

    def test_vague_one_word_job_request_title_rejected_while_clear_title_passes(self):
        self.client.force_login(self.seeker)
        bad = self.client.post(
            reverse("seekers:create"),
            {
                "title": "Partime",
                "district": "madurai",
                "category": "other",
                "description": "Looking for part-time photography work across Madurai.",
            },
        )
        self.assertEqual(bad.status_code, 200)
        self.assertFalse(JobRequest.objects.filter(title="Partime").exists())

        good = self.client.post(
            reverse("seekers:create"),
            {
                "title": "Part-time Photographer in Madurai",
                "district": "madurai",
                "category": "other",
                "description": "Looking for weekend wedding and event photography work across Madurai.",
            },
        )
        self.assertEqual(good.status_code, 302)
        self.assertTrue(JobRequest.objects.filter(title="Part-time Photographer in Madurai").exists())

    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
        EMAIL_RESET_CONFIGURED=True,
    )
    def test_dm_email_notifications_fire_on_request_and_accept_when_smtp_enabled(self):
        post = JobRequest.objects.create(
            author=self.seeker,
            title="Accountant with Tally in Salem",
            district="salem",
            category="other",
            description="Four years GST and Tally Prime experience in Salem.",
        )
        self.client.force_login(self.employer)
        self.client.post(
            reverse("dm:start-post", args=[post.slug]),
            {"body": "Hi Kavin, we have an office accounts opening in Salem."},
            HTTP_HOST="velaipechu.com",
        )
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["hired-s@example.com"])
        self.assertIn("New message request", mail.outbox[0].subject)

        thread = DirectThread.objects.get()
        self.client.force_login(self.seeker)
        self.client.post(reverse("dm:accept", args=[thread.public_id]), HTTP_HOST="velaipechu.com")
        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual(mail.outbox[1].to, ["hired-e@example.com"])
        self.assertIn("accepted your message request", mail.outbox[1].subject)

    def test_split_css_and_form_ux_js_syntax(self):
        self.assertTrue((ROOT / "static" / "css" / "profiles-dm.css").exists())
        form_js = ROOT / "static" / "js" / "form-ux.js"
        self.assertTrue(form_js.exists())
        src = form_js.read_text(encoding="utf-8")
        self.assertIn("ev.submitter", src)
        self.assertIn('addEventListener("pageshow"', src)
        node = shutil.which("node")
        if node:
            chk = subprocess.run([node, "--check", str(form_js)], capture_output=True, text=True, check=False)
            self.assertEqual(chk.returncode, 0, chk.stderr)
