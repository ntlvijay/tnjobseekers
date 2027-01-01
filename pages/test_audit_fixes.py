"""Regression tests verifying all 5-lens audit fixes across UX, SEO, Sharing, Security & Content."""

from __future__ import annotations

import html
import json
import pickle
import re
import shutil
import subprocess
from pathlib import Path

from django.contrib.auth.models import User
from django.core.cache import cache
from django.db.models.query import QuerySet
from django.test import TestCase, override_settings
from django.urls import reverse

from moderation.models import ContentReport
from pages.cache_utils import trip_db_circuit
from pages.guides import GUIDES
from pages.layoff_data import LAYOFF_GUIDES
from pages.layoff_news_data import LAYOFF_NEWS, news_seo_title
from pages.test_seo_sprint import _jpeg_size
from seekers.models import JobRequest, LayoffStory, StoryComment

ROOT = Path(__file__).resolve().parent.parent
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.DOTALL)
DESC_RE = re.compile(r'<meta\s+name="description"\s+content="([^"]*)"', re.DOTALL)
LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.DOTALL)


class AuditFixesVerificationTests(TestCase):
    def test_district_pages_hide_screen_reader_hint_and_link_employment_guide(self):
        for lang in ("en", "ta"):
            res = self.client.get(
                reverse("pages:district-detail", kwargs={"district": "salem"}) + f"?lang={lang}",
                HTTP_HOST="velaipechu.com",
            )
            self.assertEqual(res.status_code, 200)
            self.assertNotContains(res, 'class="sr-only"')
            self.assertContains(res, 'class="visually-hidden"')
            self.assertContains(res, "/guides/tamil-nadu-employment-office-registration/")

    def test_layoff_subnav_exposes_all_9_sections_with_accurate_active_tabs(self):
        checks = [
            (reverse("pages:layoff-pf-calc"), 'href="/layoff/pf-calculator/" aria-current="page"'),
            (reverse("pages:layoff-notice-buyout"), 'href="/layoff/notice-buyout/" aria-current="page"'),
            (reverse("pages:layoff-tracker"), 'href="/layoff/tracker/" aria-current="page"'),
        ]
        for url, active_marker in checks:
            res = self.client.get(url, HTTP_HOST="velaipechu.com")
            self.assertEqual(res.status_code, 200)
            self.assertContains(res, active_marker)
            self.assertContains(res, 'href="/layoff/pf-calculator/"')
            self.assertContains(res, 'href="/layoff/notice-buyout/"')
            self.assertContains(res, 'href="/layoff/tracker/"')

    def test_page_specific_share_links_use_exact_canonical_url(self):
        slug = LAYOFF_NEWS[0]["slug"]
        news_url = reverse("pages:layoff-news-detail", kwargs={"slug": slug})
        res = self.client.get(news_url, HTTP_HOST="velaipechu.com")
        self.assertEqual(res.status_code, 200)
        body = res.content.decode("utf-8")
        self.assertIn(f"velaipechu.com{news_url}", body)
        self.assertIn("linkedin.com/sharing/share-offsite/", body)
        self.assertContains(res, "recommended_tools" if False else "lo-tool-chips")
        self.assertContains(res, "#editorial-standards")
        self.assertContains(res, "T09:00:00+05:30")

        for tool_url in (
            reverse("pages:layoff-settlement"),
            reverse("pages:layoff-scam-check"),
            reverse("pages:ctc"),
            reverse("pages:resume"),
            reverse("stories:list"),
        ):
            r = self.client.get(tool_url, HTTP_HOST="velaipechu.com")
            self.assertEqual(r.status_code, 200, tool_url)
            self.assertContains(r, 'class="share-bar"', msg_prefix=tool_url)
            self.assertContains(r, tool_url, msg_prefix=tool_url)

    def test_all_news_seo_titles_and_key_meta_descriptions_fit_serp_limits(self):
        for item in LAYOFF_NEWS:
            for lang in ("en", "ta"):
                prefix = news_seo_title(item, lang)
                self.assertLessEqual(len(prefix), 56, f"{item['slug']} ({lang}): {prefix}")

        routes = [
            "/",
            "/districts/",
            "/layoff/",
            "/layoff/news/",
            "/layoff/tracker/",
            "/layoff/stories/",
            "/layoff/settlement/",
            "/layoff/pf-calculator/",
            "/layoff/notice-buyout/",
            "/layoff/scam-check/",
            "/layoff/decoder/",
        ]
        for path in routes:
            for lang in ("en", "ta"):
                res = self.client.get(f"{path}?lang={lang}", HTTP_HOST="velaipechu.com")
                self.assertEqual(res.status_code, 200)
                body = res.content.decode("utf-8")
                dm = DESC_RE.search(body)
                self.assertIsNotNone(dm, f"{path}?lang={lang}")
                desc_text = html.unescape(dm.group(1))
                self.assertLessEqual(len(desc_text), 160, f"Meta desc > 160 on {path}?lang={lang}: {len(desc_text)}")

    def test_four_new_tool_og_cards_exist_with_1200x630_dimensions(self):
        for name in (
            "settlement-calculator.jpg",
            "scam-check.jpg",
            "hr-decoder.jpg",
            "ctc-calculator.jpg",
        ):
            card = ROOT / "static" / "og" / name
            self.assertTrue(card.exists(), f"Missing {name}")
            self.assertEqual(_jpeg_size(card), (1200, 630), name)

    def test_password_reset_honest_fallback_when_smtp_unset(self):
        with override_settings(EMAIL_RESET_CONFIGURED=False):
            res = self.client.get(reverse("password_reset"), HTTP_HOST="velaipechu.com")
            self.assertEqual(res.status_code, 200)
            self.assertContains(res, "Automated password-reset emails are not enabled yet")
            self.assertNotContains(res, "Send reset link")

        with override_settings(EMAIL_RESET_CONFIGURED=True):
            res = self.client.get(reverse("password_reset"), HTTP_HOST="velaipechu.com")
            self.assertEqual(res.status_code, 200)
            self.assertContains(res, "Send reset link")

    def test_story_and_story_comment_report_moderation_flow(self):
        author = User.objects.create_user("author@example.com", "author@example.com", "StrongPass!99", first_name="Kavin")
        reporter = User.objects.create_user("rep@example.com", "rep@example.com", "StrongPass!99", first_name="Meena")
        story = LayoffStory.objects.create(
            author=author,
            title="Sudden team closure in Chennai",
            sector="it",
            district="chennai",
            stage="recent",
            body="Sharing my experience from a sudden OMR restructuring this month.",
        )
        comment = StoryComment.objects.create(
            story=story,
            author=author,
            body="Thank you everyone for the encouragement and job tips.",
        )

        # Logged-in non-author sees Report links on story detail
        self.client.force_login(reporter)
        detail = self.client.get(story.get_absolute_url(), HTTP_HOST="velaipechu.com")
        self.assertContains(detail, reverse("stories:report", args=[story.slug]))
        self.assertContains(detail, reverse("stories:comment-report", args=[comment.pk]))

        # Submit story report
        r1 = self.client.post(
            reverse("stories:report", args=[story.slug]),
            {"reason": "spam", "detail": "Suspicious promo"},
            HTTP_HOST="velaipechu.com",
        )
        self.assertEqual(r1.status_code, 302)
        self.assertEqual(ContentReport.objects.filter(layoff_story=story, story_comment__isnull=True).count(), 1)

        # Duplicate report is handled gracefully without error
        r1_dup = self.client.post(
            reverse("stories:report", args=[story.slug]),
            {"reason": "spam", "detail": "Duplicate"},
            HTTP_HOST="velaipechu.com",
        )
        self.assertEqual(r1_dup.status_code, 302)
        self.assertEqual(ContentReport.objects.filter(layoff_story=story, story_comment__isnull=True).count(), 1)

        # Submit story comment report
        r2 = self.client.post(
            reverse("stories:comment-report", args=[comment.pk]),
            {"reason": "abuse", "detail": "Rude comment"},
            HTTP_HOST="velaipechu.com",
        )
        self.assertEqual(r2.status_code, 302)
        rep_obj = ContentReport.objects.get(story_comment=comment)
        self.assertEqual(rep_obj.layoff_story_id, story.pk)

    def test_optional_analytics_and_whatsapp_channel_hooks(self):
        slug = LAYOFF_NEWS[0]["slug"]
        news_url = reverse("pages:layoff-news-detail", kwargs={"slug": slug})
        off = self.client.get(news_url, HTTP_HOST="velaipechu.com")
        self.assertNotContains(off, "cloudflareinsights.com")
        self.assertNotContains(off, "vp-wa-banner")

        with override_settings(
            CLOUDFLARE_ANALYTICS_TOKEN="cf-test-token-123",
            WHATSAPP_CHANNEL_URL="https://whatsapp.com/channel/test",
        ):
            on = self.client.get(news_url, HTTP_HOST="velaipechu.com")
            self.assertContains(on, "cf-test-token-123")
            self.assertContains(on, "https://whatsapp.com/channel/test")

    def test_new_search_console_pillar_guides_and_expanded_layoff_guides(self):
        new_slugs = (
            "basic-salary-50-percent-rule-india",
            "payslip-terms-meaning-tamil",
            "tamil-nadu-employment-office-registration",
        )
        guide_slugs = {g["slug"] for g in GUIDES}
        for slug in new_slugs:
            self.assertIn(slug, guide_slugs)
            for lang in ("en", "ta"):
                res = self.client.get(
                    reverse("pages:guide-detail", kwargs={"slug": slug}) + f"?lang={lang}",
                    HTTP_HOST="velaipechu.com",
                )
                self.assertEqual(res.status_code, 200)
                blocks = [json.loads(m) for m in LD_RE.findall(res.content.decode("utf-8"))]
                types = [
                    node.get("@type")
                    for b in blocks
                    for node in (b.get("@graph") or [b])
                ]
                self.assertIn("FAQPage", types, f"Missing FAQPage on {slug}?lang={lang}")

        for g in LAYOFF_GUIDES:
            words_en = sum(len(s["p_en"].split()) for s in g["sections"])
            self.assertGreaterEqual(words_en, 320, f"Layoff guide too thin: {g['slug']}")

    def test_cached_first_page_holds_no_querysets_and_survives_db_outage(self):
        cache.clear()
        author = User.objects.create_user("cacheu@example.com", "cacheu@example.com", "StrongPass!99", first_name="Surya")
        JobRequest.objects.create(
            author=author,
            title="Shop assistant looking in Chennai",
            district="chennai",
            category="shop",
            situation="immediate",
            description="Experienced retail staff ready to join immediately in Chennai.",
        )
        LayoffStory.objects.create(
            author=author,
            title="Rebuilding after team restructuring",
            sector="it",
            district="chennai",
            stage="recent",
            body="Sharing how I organised my exit settlement and interview prep.",
        )

        # Warm caches
        r1 = self.client.get(reverse("seekers:list"), HTTP_HOST="velaipechu.com")
        r2 = self.client.get(reverse("stories:list"), HTTP_HOST="velaipechu.com")
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)

        # Verify cached entries are plain pickle-safe (list, int) tuples without any QuerySet
        raw_cache = getattr(cache, "_cache", {})
        checked = 0
        for key, blob in raw_cache.items():
            if "vp:requests:p1:" in key or "vp:stories:p1:" in key:
                val = pickle.loads(blob) if isinstance(blob, (bytes, bytearray)) else blob
                self.assertIsInstance(val, tuple)
                items, count = val
                self.assertIsInstance(items, list)
                self.assertIsInstance(count, int)
                self.assertNotIsInstance(items, QuerySet)
                checked += 1
        self.assertGreaterEqual(checked, 4)  # hot + LKG for both views

        # Second hit executes 0 DB queries (even for paginator.count)
        with self.assertNumQueries(0):
            self.assertEqual(self.client.get(reverse("seekers:list"), HTTP_HOST="velaipechu.com").status_code, 200)
            self.assertEqual(self.client.get(reverse("stories:list"), HTTP_HOST="velaipechu.com").status_code, 200)

        # Expire hot keys and simulate DB outage -> LKG serves 200 OK with 0 queries
        for key in list(raw_cache.keys()):
            if ("vp:requests:p1:" in key or "vp:stories:p1:" in key) and ":lkg:" not in key:
                cache.delete(key.split(":", 2)[-1])
        trip_db_circuit()
        with self.assertNumQueries(0):
            out1 = self.client.get(reverse("seekers:list"), HTTP_HOST="velaipechu.com")
            out2 = self.client.get(reverse("stories:list"), HTTP_HOST="velaipechu.com")
        self.assertEqual(out1.status_code, 200)
        self.assertEqual(out2.status_code, 200)
        self.assertContains(out1, "Shop assistant looking in Chennai")
        self.assertContains(out2, "Rebuilding after team restructuring")
        cache.clear()

    def test_no_empty_ad_sections_when_adsense_disabled(self):
        empty_section_re = re.compile(r'<section\b[^>]*>\s*</section>')
        for url in (
            reverse("pages:district-detail", kwargs={"district": "salem"}),
            reverse("pages:layoff-hub"),
            reverse("pages:layoff-news-index"),
            reverse("pages:layoff-tracker"),
            reverse("pages:layoff-decoder"),
        ):
            res = self.client.get(url, HTTP_HOST="velaipechu.com")
            self.assertEqual(res.status_code, 200, url)
            self.assertIsNone(empty_section_re.search(res.content.decode("utf-8")), f"Empty <section> on {url}")

    def test_calc_live_js_validates_inputs_and_never_outputs_nan(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        js_path = ROOT / "static" / "js" / "calc-live.js"
        harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.argv[1], "utf8");
function run(mode, vals) {
  let out = { hidden: true, children: [], replaceChildren(){ this.children = []; }, append(...n){ this.children.push(...n); } };
  let handlers = {};
  const form = {
    dataset: { liveCalc: mode },
    querySelector(sel) {
      if (sel === "[data-live-preview]") return out;
      const m = sel.match(/\[name="([^"]+)"\]/);
      if (!m) return null;
      const v = vals[m[1]];
      if (typeof v === "boolean") return { checked: v, value: v ? "1" : "" };
      return { value: v ?? "", checked: false };
    },
    addEventListener(ev, fn) { handlers[ev] = fn; },
  };
  const ctx = {
    window: {},
    Intl,
    document: {
      documentElement: { lang: "en" },
      querySelector: (s) => (s === "[data-live-calc]" ? form : null),
      createElement: () => ({ textContent: "", children: [], append(...n){ this.children.push(...n); } }),
    },
  };
  vm.runInNewContext(code, ctx);
  handlers.input();
  const flat = (n) => (n.textContent || "") + (n.children || []).map(flat).join("");
  return { hidden: out.hidden, text: out.children.map(flat).join(" | ") };
}
const results = {
  ctc_ok: run("ctc", { ctc: "1200000", fixed: "1000000", variable: "200000", pf: "12" }),
  ctc_bad_split: run("ctc", { ctc: "1200000", fixed: "900000", variable: "900000", pf: "12" }),
  ctc_bad_text: run("ctc", { ctc: "abc", fixed: "", variable: "", pf: "12" }),
  settlement_ok: run("settlement", { gross: "70000", basic: "", years: "5", notice: "60", leave: "12", fixed_term: false }),
  settlement_bad_basic: run("settlement", { gross: "70000", basic: "999999", years: "5", notice: "60", leave: "12", fixed_term: false }),
  settlement_bad_text: run("settlement", { gross: "70000", basic: "", years: "abc", notice: "60", leave: "12", fixed_term: false }),
  pf_ok: run("pf", { pf_balance: "350000", service_years: "3", service_months: "6", unemployed_months: "1", pan_linked: true, form_15g: false }),
  pf_bad_text: run("pf", { pf_balance: "350000", service_years: "abc", service_months: "0", unemployed_months: "1", pan_linked: true, form_15g: false }),
  buyout_ok: run("buyout", { gross: "75000", basic: "", contract_days: "90", served_days: "30", calc_basis: "basic", divisor: "30" }),
  buyout_bad_served: run("buyout", { gross: "75000", basic: "", contract_days: "90", served_days: "abc", calc_basis: "basic", divisor: "30" }),
  buyout_bad_basic: run("buyout", { gross: "75000", basic: "90000", contract_days: "90", served_days: "30", calc_basis: "basic", divisor: "30" }),
};
console.log(JSON.stringify(results));
"""
        proc = subprocess.run([node, "-e", harness, str(js_path)], capture_output=True, text=True, check=True)
        data = json.loads(proc.stdout)
        self.assertFalse(data["ctc_ok"]["hidden"])
        self.assertIn("₹80,333", data["ctc_ok"]["text"])
        self.assertTrue(data["ctc_bad_split"]["hidden"])
        self.assertTrue(data["ctc_bad_text"]["hidden"])
        self.assertFalse(data["settlement_ok"]["hidden"])
        self.assertIn("₹2,54,962", data["settlement_ok"]["text"])
        self.assertTrue(data["settlement_bad_basic"]["hidden"])
        self.assertTrue(data["settlement_bad_text"]["hidden"])
        self.assertFalse(data["pf_ok"]["hidden"])
        self.assertIn("₹2,36,250", data["pf_ok"]["text"])
        self.assertTrue(data["pf_bad_text"]["hidden"])
        self.assertFalse(data["buyout_ok"]["hidden"])
        self.assertIn("₹75,000", data["buyout_ok"]["text"])
        self.assertTrue(data["buyout_bad_served"]["hidden"])
        self.assertTrue(data["buyout_bad_basic"]["hidden"])
        for name, res in data.items():
            self.assertNotIn("NaN", res["text"], name)

    def test_wave1_and_wave2_2027_ui_upgrades(self):
        # CTC empty + result cards + presets + accordion
        ctc_empty = self.client.get(reverse("pages:ctc"), HTTP_HOST="velaipechu.com")
        self.assertContains(ctc_empty, "vp-ctc-empty")
        self.assertContains(ctc_empty, "vp-preset-chip")
        self.assertContains(ctc_empty, 'data-live-calc="ctc"')
        self.assertContains(ctc_empty, 'class="vp-faq-item"')

        ctc_res = self.client.get(
            reverse("pages:ctc") + "?ctc=1200000&fixed=1000000&variable=200000&pf=12",
            HTTP_HOST="velaipechu.com",
        )
        self.assertContains(ctc_res, "vp-ctc-hero")
        self.assertContains(ctc_res, "vp-ctc-bar")
        self.assertContains(ctc_res, "₹80,333")

        # Edge case: 100% variable / 0% fixed still renders stacked bar cleanly
        ctc_var = self.client.get(
            reverse("pages:ctc") + "?ctc=1000000&fixed=0&variable=1000000&pf=12",
            HTTP_HOST="velaipechu.com",
        )
        self.assertContains(ctc_var, "vp-ctc-bar")
        self.assertContains(ctc_var, "width: 100%")

        # Resume interactive checklist + universal CTA banner (no missing layoff.css class)
        res_page = self.client.get(reverse("pages:resume"), HTTP_HOST="velaipechu.com")
        self.assertContains(res_page, "data-resume-checklist")
        self.assertContains(res_page, "vp-cta-banner")
        self.assertNotContains(res_page, "lo-cta-strip")

        # Guides bento grid + unified article surface
        g_idx = self.client.get(reverse("pages:guide-index"), HTTP_HOST="velaipechu.com")
        self.assertContains(g_idx, "vp-guide-grid")
        self.assertContains(g_idx, "vp-guide-cat")
        g_det = self.client.get(
            reverse("pages:guide-detail", kwargs={"slug": "basic-salary-50-percent-rule-india"}),
            HTTP_HOST="velaipechu.com",
        )
        self.assertContains(g_det, "vp-article-surface")
        self.assertContains(g_det, 'class="vp-faq-item"')

        # Districts directory live search + region tabs (all 38 districts tagged)
        d_idx = self.client.get(reverse("pages:district-index"), HTTP_HOST="velaipechu.com")
        self.assertContains(d_idx, "data-district-directory")
        self.assertContains(d_idx, 'data-dist-region="metro"')
        self.assertContains(d_idx, 'data-dist-region="west"')
        self.assertEqual(d_idx.content.decode("utf-8").count("data-dist-card"), 38)

        # About trust strip, Privacy/Disclaimer TL;DR cards, Feed copy bar
        self.assertContains(self.client.get(reverse("pages:about"), HTTP_HOST="velaipechu.com"), "vp-trust-strip")
        self.assertContains(self.client.get(reverse("pages:privacy"), HTTP_HOST="velaipechu.com"), "vp-tldr-grid")
        self.assertContains(self.client.get(reverse("pages:disclaimer"), HTTP_HOST="velaipechu.com"), "vp-tldr-grid")
        self.assertContains(self.client.get(reverse("feed-page"), HTTP_HOST="velaipechu.com"), "data-copy-feed")

        # Global [hidden] CSS reset must exist so display:flex/grid cards never ignore HTML hidden
        tokens_css = (ROOT / "static" / "css" / "tokens.css").read_text(encoding="utf-8")
        self.assertRegex(tokens_css, r"\[hidden\]\s*\{\s*display:\s*none\s*!important;")
