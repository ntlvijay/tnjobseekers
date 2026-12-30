"""Focused Track 3 SEO, structured data, hreflang, sitemap, and content integrity tests."""

from __future__ import annotations

import json
import re
import struct
import xml.etree.ElementTree as ET
from pathlib import Path

from django.contrib.auth.models import User
from django.test import RequestFactory, TestCase
from django.urls import reverse

from listings.choices import District
from pages.districts_data import _DETAILS, get_district_info
from pages.guides import GUIDES
from pages.layoff_data import LAYOFF_GUIDES, LAYOFF_LASTMOD
from pages.layoff_news_data import LAYOFF_NEWS
from pages.layoff_tracker_data import TRACKER_ROWS, news_for_district
from pages.seo import (
    INDEX_DIRECTIVE,
    NOINDEX_DIRECTIVE,
    breadcrumb_ld,
    canonical_url,
    discussion_ld,
    graph_ld,
    hreflang_links,
    robots_for_request,
    sitemap_pairs,
    tool_ld,
    website_graph,
)
from seekers.models import JobRequest

ROOT = Path(__file__).resolve().parent.parent
LD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.DOTALL)


def _jpeg_size(path: Path) -> tuple[int, int] | None:
    data = path.read_bytes()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            break
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    return None


class CanonicalHreflangAndRobotsTests(TestCase):
    def setUp(self):
        self.rf = RequestFactory()

    def test_canonical_and_hreflang_strip_polluting_params_on_non_listing_pages(self):
        req = self.rf.get("/?district=chennai&q=python&page=3&utm_source=x", HTTP_HOST="velaipechu.com")
        self.assertEqual(canonical_url(req), "http://velaipechu.com/")
        links = {item["lang"]: item["href"] for item in hreflang_links(req)}
        self.assertEqual(links["en-IN"], "http://velaipechu.com/")
        self.assertEqual(links["ta-IN"], "http://velaipechu.com/?lang=ta")
        self.assertEqual(links["x-default"], "http://velaipechu.com/")

        news_req = self.rf.get("/layoff/news/?q=tcs&district=chennai&lang=ta", HTTP_HOST="velaipechu.com")
        self.assertEqual(canonical_url(news_req), "http://velaipechu.com/layoff/news/?lang=ta")

    def test_requests_canonical_validates_facets_and_normalizes_page(self):
        valid = self.rf.get("/requests/?district=chennai&page=02&lang=ta", HTTP_HOST="velaipechu.com")
        self.assertEqual(
            canonical_url(valid),
            "http://velaipechu.com/requests/?district=chennai&page=2&lang=ta",
        )
        self.assertEqual(robots_for_request(valid), INDEX_DIRECTIVE)

        bogus = self.rf.get("/requests/?district=invalid_place&page=abc", HTTP_HOST="velaipechu.com")
        self.assertEqual(canonical_url(bogus), "http://velaipechu.com/requests/")
        self.assertEqual(robots_for_request(bogus), NOINDEX_DIRECTIVE)

        page1 = self.rf.get("/requests/?district=salem&page=1", HTTP_HOST="velaipechu.com")
        self.assertEqual(canonical_url(page1), "http://velaipechu.com/requests/?district=salem")

        notice = self.rf.get("/requests/?situation=notice", HTTP_HOST="velaipechu.com")
        self.assertEqual(canonical_url(notice), "http://velaipechu.com/requests/?situation=notice")
        self.assertEqual(robots_for_request(notice), INDEX_DIRECTIVE)

        for value, _label in JobRequest.Situation.choices:
            sit_req = self.rf.get(f"/requests/?situation={value}", HTTP_HOST="velaipechu.com")
            self.assertEqual(canonical_url(sit_req), f"http://velaipechu.com/requests/?situation={value}")
            self.assertEqual(robots_for_request(sit_req), INDEX_DIRECTIVE)

        unicode_page = self.rf.get("/requests/?page=%C2%B2", HTTP_HOST="velaipechu.com")
        self.assertEqual(canonical_url(unicode_page), "http://velaipechu.com/requests/")

    def test_stories_canonical_keeps_valid_page_and_strips_facets(self):
        paged = self.rf.get("/layoff/stories/?page=2", HTTP_HOST="velaipechu.com")
        self.assertEqual(canonical_url(paged), "http://velaipechu.com/layoff/stories/?page=2")
        self.assertEqual(robots_for_request(paged), INDEX_DIRECTIVE)

        filtered = self.rf.get("/layoff/stories/?stage=recent&sector=it", HTTP_HOST="velaipechu.com")
        self.assertEqual(canonical_url(filtered), "http://velaipechu.com/layoff/stories/")
        self.assertEqual(robots_for_request(filtered), NOINDEX_DIRECTIVE)


class StructuredDataAndSitemapTests(TestCase):
    def setUp(self):
        self.rf = RequestFactory()

    def test_website_graph_has_ids_and_logo_dimensions(self):
        req = self.rf.get("/", HTTP_HOST="velaipechu.com")
        data = website_graph(req)
        self.assertEqual(data["@id"], "http://velaipechu.com/#website")
        self.assertEqual(data["publisher"]["@id"], "http://velaipechu.com/#organization")
        self.assertEqual(data["publisher"]["logo"]["width"], 512)
        self.assertEqual(data["publisher"]["logo"]["height"], 512)
        self.assertEqual(data["inLanguage"], ["en-IN", "ta-IN"])

    def test_tool_ld_and_breadcrumb_ld_localize_for_tamil(self):
        req = self.rf.get("/layoff/pf-calculator/?lang=ta", HTTP_HOST="velaipechu.com")
        schema = tool_ld(req, "PF கணக்கீடு", "EPFO கணக்கீடு", category="FinanceApplication")
        self.assertEqual(schema["url"], "http://velaipechu.com/layoff/pf-calculator/?lang=ta")
        self.assertEqual(schema["inLanguage"], "ta-IN")
        self.assertEqual(schema["provider"]["@id"], "http://velaipechu.com/#organization")

        crumbs = [
            {"name": "முகப்பு", "url": "http://velaipechu.com/"},
            {"name": "பணிநீக்க உதவி", "url": "http://velaipechu.com/layoff/"},
        ]
        bc = breadcrumb_ld(req, crumbs)
        self.assertEqual(bc["itemListElement"][0]["item"], "http://velaipechu.com/?lang=ta")
        self.assertEqual(bc["itemListElement"][1]["item"], "http://velaipechu.com/layoff/?lang=ta")

    def test_discussion_ld_includes_interaction_statistic_and_localized_url(self):
        user = User.objects.create_user("seo@example.com", "seo@example.com", "StrongPass!99", first_name="Arun")
        post = JobRequest.objects.create(
            author=user,
            title="Python developer in Chennai",
            district="chennai",
            category="it",
            description="Three years Django experience on OMR.",
        )
        req = self.rf.get(post.get_absolute_url() + "?lang=ta", HTTP_HOST="velaipechu.com")
        data = discussion_ld(req, post, comment_count=4)
        self.assertTrue(data["url"].endswith("?lang=ta"))
        self.assertEqual(data["inLanguage"], "ta-IN")
        self.assertEqual(data["commentCount"], 4)
        self.assertEqual(data["interactionStatistic"]["@type"], "InteractionCounter")
        self.assertEqual(data["interactionStatistic"]["userInteractionCount"], 4)

    def test_graph_ld_removes_nested_context(self):
        req = self.rf.get("/", HTTP_HOST="velaipechu.com")
        wrapped = graph_ld(
            breadcrumb_ld(req, [{"name": "Home", "url": "http://velaipechu.com/"}]),
            tool_ld(req, "Calc", "Desc"),
        )
        self.assertEqual(wrapped["@context"], "https://schema.org")
        self.assertEqual(len(wrapped["@graph"]), 2)
        for node in wrapped["@graph"]:
            self.assertNotIn("@context", node)

    def test_sitemap_uses_dynamic_lastmod_and_valid_hreflang_clusters(self):
        res = self.client.get("/sitemap.xml", HTTP_HOST="velaipechu.com")
        self.assertEqual(res.status_code, 200)
        root = ET.fromstring(res.content)
        ns = {
            "sm": "http://www.sitemaps.org/schemas/sitemap/0.9",
            "xhtml": "http://www.w3.org/1999/xhtml",
        }
        urls_by_loc = {}
        for url_el in root.findall("sm:url", ns):
            loc = url_el.find("sm:loc", ns).text
            lastmod = url_el.find("sm:lastmod", ns).text
            alts = {
                link.attrib["hreflang"]: link.attrib["href"]
                for link in url_el.findall("xhtml:link", ns)
            }
            urls_by_loc[loc] = (lastmod, alts)
            self.assertEqual(set(alts.keys()), {"en-IN", "ta-IN", "x-default"})

        # Layoff section pages reflect LAYOFF_LASTMOD
        self.assertGreaterEqual(urls_by_loc["http://velaipechu.com/layoff/"][0], LAYOFF_LASTMOD)
        self.assertEqual(
            urls_by_loc["http://velaipechu.com/layoff/news/"][0],
            max(a.get("lastmod") or a["published"] for a in LAYOFF_NEWS),
        )
        # Utility legal pages have single locale <loc> but full hreflang cluster
        self.assertIn("http://velaipechu.com/about/", urls_by_loc)
        self.assertNotIn("http://velaipechu.com/about/?lang=ta", urls_by_loc)
        self.assertEqual(
            urls_by_loc["http://velaipechu.com/about/"][1]["ta-IN"],
            "http://velaipechu.com/about/?lang=ta",
        )


class OgCardsAndCrossLinksTests(TestCase):
    def test_all_og_cards_exist_with_exact_1200x630_dimensions(self):
        for item in LAYOFF_NEWS:
            card = ROOT / "static" / "og" / "news" / f"{item['slug']}.jpg"
            self.assertTrue(card.exists(), f"Missing news OG card: {card}")
            self.assertEqual(_jpeg_size(card), (1200, 630), f"Wrong OG dimensions: {card}")

        for name in ("pf-calculator.jpg", "notice-buyout.jpg", "layoff-tracker.jpg", "layoff-stories.jpg"):
            card = ROOT / "static" / "og" / name
            self.assertTrue(card.exists(), f"Missing tool OG card: {card}")
            self.assertEqual(_jpeg_size(card), (1200, 630), f"Wrong OG dimensions: {card}")

    def test_all_districts_and_tracker_crosslinks_are_valid(self):
        valid_districts = {slug for slug, _ in District.choices}
        valid_news = {item["slug"] for item in LAYOFF_NEWS}

        self.assertEqual(set(_DETAILS.keys()), valid_districts)
        for slug in valid_districts:
            info_en = get_district_info(slug, "en")
            info_ta = get_district_info(slug, "ta")
            self.assertTrue(info_en["hubs"] and info_ta["hubs"], slug)
            self.assertGreaterEqual(len(info_en["nearby"]), 3, slug)
            for nb in info_en["nearby"]:
                self.assertIn(nb["slug"], valid_districts)
                self.assertNotEqual(nb["slug"], slug)
            cards = news_for_district(slug, "en")
            self.assertEqual(len(cards), 3, slug)
            self.assertEqual(len({c["slug"] for c in cards}), 3, f"Duplicate news cards for {slug}")
            for card in cards:
                self.assertIn(card["slug"], valid_news)

        for row in TRACKER_ROWS:
            self.assertIn(row["news_slug"], valid_news)
            self.assertIn(row["district_slug"], valid_districts)

        # Tailored regional cross-links for major industrial/textile/tier-2 IT districts
        self.assertIn(
            "coimbatore-hosur-auto-ev-manufacturing-shift",
            {c["slug"] for c in news_for_district("ranipet", "en")},
        )
        self.assertIn(
            "tiruppur-salem-erode-textile-msme-job-shifts",
            {c["slug"] for c in news_for_district("virudhunagar", "en")},
        )
        self.assertIn(
            "global-tech-ai-automation-layoffs-india-impact",
            {c["slug"] for c in news_for_district("kanniyakumari", "en")},
        )

    def test_all_layoff_news_sources_and_bilingual_parity(self):
        blocked_hosts = ("business-standard.com", "reuters.com", "moneycontrol.com")
        for item in LAYOFF_NEWS:
            slug = item["slug"]
            self.assertTrue(item["title_en"].strip() and item["title_ta"].strip(), slug)
            self.assertTrue(item["summary_en"].strip() and item["summary_ta"].strip(), slug)
            self.assertTrue(item["takeaway_en"].strip() and item["takeaway_ta"].strip(), slug)
            self.assertEqual(len(item["checklist_en"]), len(item["checklist_ta"]), slug)
            self.assertGreaterEqual(len(item["sections"]), 3, slug)
            for sec in item["sections"]:
                self.assertTrue(sec["h_en"].strip() and sec["h_ta"].strip(), slug)
                self.assertTrue(sec["p_en"].strip() and sec["p_ta"].strip(), slug)

            sources = item.get("sources", ())
            self.assertGreaterEqual(len(sources), 3, f"{slug} has fewer than 3 sources")
            self.assertTrue(any(s.get("official") for s in sources), f"{slug} missing official portal source")
            for src in sources:
                self.assertTrue(src["name_en"].strip() and src["name_ta"].strip(), slug)
                self.assertTrue(src["note_en"].strip() and src["note_ta"].strip(), slug)
                self.assertTrue(src["url"].startswith("https://"), f"Non-HTTPS source in {slug}: {src['url']}")
                for bad in blocked_hosts:
                    self.assertNotIn(bad, src["url"].lower(), f"Blocked/403 host in {slug}: {src['url']}")
            if slug == "epfo-pf-withdrawal-date-of-exit-after-layoff-news":
                urls = {s["url"] for s in sources}
                self.assertIn("https://unifiedportal-mem.epfindia.gov.in/memberinterface/", urls)
                self.assertIn("https://www.epfo.gov.in/", urls)

    def test_key_pages_render_valid_json_ld_in_english_and_tamil(self):
        routes = [
            reverse("home"),
            reverse("pages:layoff-hub"),
            reverse("pages:layoff-pf-calc"),
            reverse("pages:layoff-notice-buyout"),
            reverse("pages:layoff-tracker"),
            reverse("pages:district-detail", kwargs={"district": "chennai"}),
            reverse("pages:layoff-news-detail", kwargs={"slug": LAYOFF_NEWS[0]["slug"]}),
            reverse("pages:guide-detail", kwargs={"slug": GUIDES[0]["slug"]}),
            reverse("pages:layoff-guide-detail", kwargs={"slug": LAYOFF_GUIDES[0]["slug"]}),
        ]
        for path in routes:
            for lang in ("en", "ta"):
                res = self.client.get(f"{path}?lang={lang}", HTTP_HOST="velaipechu.com")
                self.assertEqual(res.status_code, 200, f"{path}?lang={lang}")
                blocks = LD_RE.findall(res.content.decode("utf-8"))
                self.assertGreaterEqual(len(blocks), 1, f"Missing JSON-LD on {path}?lang={lang}")
                for block in blocks:
                    parsed = json.loads(block)
                    self.assertIn("@context", parsed)
