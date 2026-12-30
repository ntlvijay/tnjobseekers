"""Track 1 performance, micro-cache, and DB circuit breaker tests."""

import pickle
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.db import DatabaseError
from django.test import TestCase
from django.urls import reverse

from pages import views as page_views
from seekers.models import JobRequest, LayoffStory


class PageMicroCacheTests(TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_home_microcache_serves_zero_db_queries_on_warm_hit_and_invalidates_on_write(self):
        # Warm cache
        first = self.client.get(reverse("home"))
        self.assertEqual(first.status_code, 200)
        self.assertTrue(first.context["posts"])

        # Second request hits micro-cache with 0 DB queries (both EN and TA)
        with self.assertNumQueries(0):
            second_en = self.client.get(reverse("home"))
        self.assertEqual(second_en.status_code, 200)
        self.assertEqual(len(second_en.context["posts"]), len(first.context["posts"]))

        with self.assertNumQueries(0):
            second_ta = self.client.get(reverse("home") + "?lang=ta")
        self.assertEqual(second_ta.status_code, 200)

        # Creating a new JobRequest invalidates cache immediately
        user = User.objects.create_user("perf1@example.com", "perf1@example.com", "P-strong-pass-99", first_name="Arun")
        JobRequest.objects.create(
            author=user,
            title="Fresh Madurai electronics role",
            district="madurai",
            category="factory",
            description="Looking for a day shift electronics technician role in Madurai.",
        )
        refreshed = self.client.get(reverse("home"))
        self.assertEqual(refreshed.status_code, 200)
        self.assertContains(refreshed, "Fresh Madurai electronics role")

    def test_district_detail_microcache_skips_count_query_under_12_and_caches_warm_hits(self):
        url = reverse("pages:district-detail", kwargs={"district": "chennai"})
        # Warm cache
        first = self.client.get(url)
        self.assertEqual(first.status_code, 200)

        # Warm hit takes 0 DB queries
        with self.assertNumQueries(0):
            warm = self.client.get(url)
        self.assertEqual(warm.status_code, 200)
        self.assertEqual(warm.context["post_count"], first.context["post_count"])

        # Cold cache for a district with <12 posts runs only 2 queries (posts + stories, no redundant COUNT)
        cache.clear()
        ariyalur_url = reverse("pages:district-detail", kwargs={"district": "ariyalur"})
        with self.assertNumQueries(2):
            cold = self.client.get(ariyalur_url)
        self.assertEqual(cold.status_code, 200)
        self.assertEqual(cold.context["post_count"], 0)

        # Warm hit on empty district also takes 0 DB queries (legitimate empty result IS cached)
        with self.assertNumQueries(0):
            warm_empty = self.client.get(ariyalur_url)
        self.assertEqual(warm_empty.status_code, 200)

    def test_layoff_hub_and_feed_page_microcache_warm_hits_run_zero_queries(self):
        # Warm layoff hub and verify shared latest_stories cache warms home too
        hub_first = self.client.get(reverse("pages:layoff-hub"))
        self.assertEqual(hub_first.status_code, 200)
        with self.assertNumQueries(0):
            hub_warm = self.client.get(reverse("pages:layoff-hub"))
        self.assertEqual(hub_warm.status_code, 200)

        # Warm feed page
        feed_first = self.client.get(reverse("feed-page"))
        self.assertEqual(feed_first.status_code, 200)
        with self.assertNumQueries(0):
            feed_warm = self.client.get(reverse("feed-page"))
        self.assertEqual(feed_warm.status_code, 200)

    def test_cached_models_survive_pickle_roundtrip_without_extra_queries(self):
        self.client.get(reverse("home"))
        posts_key = f"vp:home:posts:{page_views._jr_cache_ver()}"
        stories_key = f"vp:latest_stories:{page_views._story_cache_ver()}"
        posts = pickle.loads(pickle.dumps(cache.get(posts_key)))
        stories = pickle.loads(pickle.dumps(cache.get(stories_key)))
        self.assertTrue(posts)
        self.assertTrue(stories)
        with self.assertNumQueries(0):
            for post in posts:
                _ = post.author_name
                _ = post.comment_count
            for story in stories:
                _ = story.author_name
                _ = story.comment_count


class DbCircuitBreakerTests(TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_database_error_trips_circuit_breaker_and_never_caches_empty_fallback(self):
        with patch.object(
            JobRequest.objects, "select_related", side_effect=DatabaseError("connection timeout")
        ) as mock_posts, patch.object(
            LayoffStory.objects, "select_related", side_effect=DatabaseError("connection timeout")
        ) as mock_stories:
            res = self.client.get(reverse("home"))

        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.context["posts"], [])
        self.assertEqual(res.context["latest_stories"], [])
        # Circuit tripped on the first failed query, so the second query was short-circuited
        self.assertEqual(mock_posts.call_count, 1)
        self.assertEqual(mock_stories.call_count, 0)
        self.assertTrue(cache.get(page_views.DB_CIRCUIT_BREAKER_KEY))
        # Empty fallback values must NEVER be cached
        self.assertIsNone(cache.get(f"vp:home:posts:{page_views._jr_cache_ver()}"))
        self.assertIsNone(cache.get(f"vp:latest_stories:{page_views._story_cache_ver()}"))

    def test_open_circuit_short_circuits_other_views_with_zero_db_queries(self):
        cache.set(page_views.DB_CIRCUIT_BREAKER_KEY, True, 30)
        for url in (
            reverse("home"),
            reverse("pages:district-index"),
            reverse("pages:district-detail", kwargs={"district": "chennai"}),
            reverse("pages:layoff-hub"),
            reverse("feed-page"),
        ):
            with self.subTest(url=url):
                with self.assertNumQueries(0):
                    res = self.client.get(url)
                self.assertEqual(res.status_code, 200)

        # Fallback results from an open circuit must not be cached
        self.assertIsNone(cache.get("vp:district_counts"))
        self.assertIsNone(cache.get(f"vp:home:posts:{page_views._jr_cache_ver()}"))
        self.assertIsNone(cache.get(f"vp:district:chennai:posts:{page_views._jr_cache_ver()}"))
        self.assertIsNone(cache.get(f"vp:layoff:urgent_posts:{page_views._jr_cache_ver()}"))

    def test_health_probes_live_db_even_when_circuit_open_and_clears_breaker_on_recovery(self):
        cache.set(page_views.DB_CIRCUIT_BREAKER_KEY, True, 30)

        # /health/ bypasses the circuit breaker, probes live Postgres, and clears vp:db_down on 200
        res = self.client.get(reverse("health"))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.content, b"ok")
        self.assertIn("no-store", res.headers.get("Cache-Control", ""))
        self.assertFalse(cache.get(page_views.DB_CIRCUIT_BREAKER_KEY))

        # After recovery, home queries DB normally again
        recovered = self.client.get(reverse("home"))
        self.assertEqual(recovered.status_code, 200)
        self.assertTrue(recovered.context["posts"])

    def test_health_returns_503_and_trips_circuit_when_db_probe_fails(self):
        from django.db import connection

        with patch.object(connection, "cursor", side_effect=DatabaseError("db down")):
            res = self.client.get(reverse("health"))
        self.assertEqual(res.status_code, 503)
        self.assertEqual(res.content, b"db")
        self.assertIn("no-store", res.headers.get("Cache-Control", ""))
        self.assertIn("noindex", res.headers.get("X-Robots-Tag", ""))
        self.assertTrue(cache.get(page_views.DB_CIRCUIT_BREAKER_KEY))


class SettingsHeadersAndAssetPerfTests(TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_whitenoise_precedes_gzip_and_locmem_and_mimetypes_are_tuned(self):
        import mimetypes
        from django.conf import settings

        mw = list(settings.MIDDLEWARE)
        sec_idx = mw.index("django.middleware.security.SecurityMiddleware")
        wn_idx = mw.index("whitenoise.middleware.WhiteNoiseMiddleware")
        gz_idx = mw.index("django.middleware.gzip.GZipMiddleware")
        self.assertEqual(wn_idx, sec_idx + 1)
        self.assertLess(wn_idx, gz_idx)

        self.assertEqual(mimetypes.guess_type("site.webmanifest")[0], "application/manifest+json")
        if "LocMemCache" in settings.CACHES["default"]["BACKEND"]:
            self.assertGreaterEqual(settings.CACHES["default"].get("OPTIONS", {}).get("MAX_ENTRIES", 0), 2000)

    def test_cache_control_and_security_headers_on_utility_endpoints(self):
        from django.test import override_settings

        robots = self.client.get(reverse("robots"))
        self.assertEqual(robots.status_code, 200)
        self.assertEqual(robots.headers.get("Cache-Control"), "public, max-age=3600")

        with override_settings(ADSENSE_CLIENT="ca-pub-1234567890123456"):
            ads = self.client.get(reverse("ads-txt"))
        self.assertEqual(ads.status_code, 200)
        self.assertEqual(ads.headers.get("Cache-Control"), "public, max-age=3600")

        verify = self.client.get("/googlef8534865187a46b4.html")
        self.assertEqual(verify.status_code, 200)
        self.assertEqual(verify.headers.get("Cache-Control"), "public, max-age=3600")

        health = self.client.get(reverse("health"))
        self.assertEqual(health.status_code, 200)
        self.assertIn("no-store", health.headers.get("Cache-Control", ""))
        self.assertIn("noindex", health.headers.get("X-Robots-Tag", ""))

        # set_lang sets no-store and honors HTTPS secure flag on cookie
        lang_https = self.client.get("/lang/ta/?next=/", secure=True)
        self.assertEqual(lang_https.status_code, 302)
        self.assertIn("no-store", lang_https.headers.get("Cache-Control", ""))
        self.assertTrue(lang_https.cookies["tn_lang"]["secure"])

    def test_json_ld_graph_localization_and_layoff_guide_article_schema(self):
        import json
        import re

        ld_re = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.DOTALL)

        def _page_graph(url):
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200, url)
            blocks = [json.loads(m) for m in ld_re.findall(res.content.decode("utf-8"))]
            self.assertGreaterEqual(len(blocks), 2, url)
            return blocks[-1]

        # Layoff guide detail now emits Article + BreadcrumbList via graph_ld without nested @context
        lg = _page_graph("/layoff/guides/forced-resignation-and-pip/?lang=ta")
        self.assertIn("@graph", lg)
        types = {node["@type"]: node for node in lg["@graph"]}
        self.assertIn("Article", types)
        self.assertIn("BreadcrumbList", types)
        self.assertEqual(types["Article"]["inLanguage"], "ta-IN")
        for node in lg["@graph"]:
            self.assertNotIn("@context", node)

        # News detail emits +05:30 ISO-8601 timestamps and Tamil localized headline
        news = _page_graph("/layoff/news/tcs-bench-restructuring-employee-guide/?lang=ta")
        news_nodes = {node["@type"]: node for node in news["@graph"]}
        self.assertIn("+05:30", news_nodes["NewsArticle"]["datePublished"])
        self.assertEqual(news_nodes["NewsArticle"]["inLanguage"], "ta-IN")
        self.assertIn("TCS", news_nodes["NewsArticle"]["headline"])
        for node in news["@graph"]:
            self.assertNotIn("@context", node)

        # PF & Notice Buyout calculators use FinanceApplication and Tamil localized names
        for path in ("/layoff/pf-calculator/?lang=ta", "/layoff/notice-buyout/?lang=ta"):
            calc = _page_graph(path)
            calc_nodes = {node["@type"]: node for node in calc["@graph"]}
            self.assertEqual(calc_nodes["WebApplication"]["applicationCategory"], "FinanceApplication")
            self.assertEqual(calc_nodes["WebApplication"]["inLanguage"], "ta-IN")
            for node in calc["@graph"]:
                self.assertNotIn("@context", node)

        # District detail uses graph_ld cleanly without nested @context
        dist = _page_graph("/districts/chennai/?lang=ta")
        dist_nodes = {node["@type"]: node for node in dist["@graph"]}
        self.assertEqual(dist_nodes["CollectionPage"]["inLanguage"], "ta-IN")
        for node in dist["@graph"]:
            self.assertNotIn("@context", node)


class Sprint2BackendPerfTests(TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_orm_only_projection_excludes_user_password_and_email_from_sql_and_cache(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        # Cold home query must not select auth_user.password or auth_user.email
        with CaptureQueriesContext(connection) as queries:
            res = self.client.get(reverse("home"))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(queries), 2)
        for q in queries:
            sql = q["sql"].lower()
            self.assertNotIn('"password"', sql)
            self.assertNotIn('"email"', sql)
            self.assertNotIn('"last_login"', sql)

        # Pickled cached rows must not contain password hashes or email PII, and must render with 0 queries
        posts_key = f"vp:home:posts:{page_views._jr_cache_ver()}"
        stories_key = f"vp:latest_stories:{page_views._story_cache_ver()}"
        posts_blob = pickle.dumps(cache.get(posts_key))
        stories_blob = pickle.dumps(cache.get(stories_key))
        self.assertNotIn(b"pbkdf2_sha256$", posts_blob)
        self.assertNotIn(b"pbkdf2_sha256$", stories_blob)

        with self.assertNumQueries(0):
            warm_en = self.client.get(reverse("home"))
            warm_ta = self.client.get(reverse("home") + "?lang=ta")
        self.assertEqual(warm_en.status_code, 200)
        self.assertEqual(warm_ta.status_code, 200)

        # District detail, layoff hub, and feed page also exclude sensitive author columns
        for url in (
            reverse("pages:district-detail", kwargs={"district": "chennai"}),
            reverse("pages:layoff-hub"),
            reverse("feed-page"),
        ):
            cache.clear()
            with CaptureQueriesContext(connection) as qctx:
                r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            for q in qctx:
                sql = q["sql"].lower()
                self.assertNotIn('"password"', sql)
                self.assertNotIn('"email"', sql)

    def test_conditional_etag_304_on_sitemaps_utilities_and_read_only_html(self):
        from django.test import override_settings

        # XML sitemaps and utility endpoints return 304 on matching If-None-Match
        for url, expected_cc in (
            (reverse("sitemap"), "public, max-age=300"),
            (reverse("news-sitemap"), "public, max-age=300"),
            (reverse("robots"), "public, max-age=3600"),
            ("/googlef8534865187a46b4.html", "public, max-age=3600"),
        ):
            first = self.client.get(url)
            self.assertEqual(first.status_code, 200, url)
            self.assertEqual(first.headers.get("Cache-Control"), expected_cc, url)
            etag = first.headers.get("ETag")
            self.assertTrue(etag and etag.startswith('W/"'), url)

            second = self.client.get(url, HTTP_IF_NONE_MATCH=etag)
            self.assertEqual(second.status_code, 304, url)
            self.assertEqual(second.content, b"")
            self.assertEqual(second.headers.get("ETag"), etag)
            self.assertEqual(second.headers.get("Cache-Control"), expected_cc)

        with override_settings(ADSENSE_CLIENT="ca-pub-1234567890123456"):
            ads1 = self.client.get(reverse("ads-txt"))
            ads2 = self.client.get(reverse("ads-txt"), HTTP_IF_NONE_MATCH=ads1.headers["ETag"])
        self.assertEqual(ads2.status_code, 304)

        # Read-only HTML views return private, no-cache + weak ETag -> 304 on repeat, 200 on lang switch
        for url in (
            reverse("home"),
            reverse("pages:district-index"),
            reverse("pages:district-detail", kwargs={"district": "chennai"}),
            reverse("pages:layoff-hub"),
            reverse("pages:layoff-news-index"),
            reverse("pages:layoff-news-detail", kwargs={"slug": "tcs-bench-restructuring-employee-guide"}),
            reverse("pages:guide-detail", kwargs={"slug": "job-scams"}),
            reverse("pages:disclaimer"),
            reverse("pages:privacy"),
        ):
            r1 = self.client.get(url)
            self.assertEqual(r1.status_code, 200, url)
            self.assertEqual(r1.headers.get("Cache-Control"), "private, no-cache", url)
            etag = r1.headers.get("ETag")
            self.assertTrue(etag, url)

            r2 = self.client.get(url, HTTP_IF_NONE_MATCH=etag)
            self.assertEqual(r2.status_code, 304, url)
            self.assertEqual(r2.content, b"")

        # Switching to Tamil via cookie yields a different ETag and returns 200 (never stale EN)
        en_home = self.client.get(reverse("home"))
        en_etag = en_home.headers["ETag"]
        self.client.get("/lang/ta/?next=/")
        ta_home = self.client.get(reverse("home"), HTTP_IF_NONE_MATCH=en_etag)
        self.assertEqual(ta_home.status_code, 200)
        self.assertNotEqual(ta_home.headers["ETag"], en_etag)

        # Explicit ?lang=ta query always returns 200 even if If-None-Match matches (preserves Set-Cookie)
        ta_explicit = self.client.get(reverse("home") + "?lang=ta", HTTP_IF_NONE_MATCH=ta_home.headers["ETag"])
        self.assertEqual(ta_explicit.status_code, 200)

    def test_cache_utils_helpers_and_supavisor_keepalive_and_brotli_requirement(self):
        from pathlib import Path
        from whitenoise.compress import Compressor
        from config.settings import _configure_postgres_pooler
        from pages import cache_utils

        # bump_cache_version increments cleanly from cold and warm states
        cache_utils.bump_cache_version("vp:test_ver")
        self.assertEqual(cache.get("vp:test_ver"), 2)
        cache_utils.bump_cache_version("vp:test_ver")
        self.assertEqual(cache.get("vp:test_ver"), 3)

        # Circuit breaker helpers
        self.assertFalse(cache_utils.db_circuit_open())
        cache_utils.trip_db_circuit(ttl=15)
        self.assertTrue(cache_utils.db_circuit_open())
        cache_utils.clear_db_circuit()
        self.assertFalse(cache_utils.db_circuit_open())

        # Supavisor pooler config adds TCP keepalives + application_name + custom connect_timeout
        supa = {"HOST": "aws-0-us-west-2.pooler.supabase.com", "PORT": "6543"}
        _configure_postgres_pooler(supa, connect_timeout=7)
        self.assertEqual(supa["OPTIONS"]["connect_timeout"], 7)
        self.assertEqual(supa["OPTIONS"]["application_name"], "velaipechu")
        self.assertEqual(supa["OPTIONS"]["keepalives"], 1)
        self.assertEqual(supa["OPTIONS"]["keepalives_idle"], 30)
        self.assertEqual(supa["OPTIONS"]["keepalives_interval"], 10)
        self.assertEqual(supa["OPTIONS"]["keepalives_count"], 3)

        local = {"HOST": "localhost", "PORT": "5432"}
        _configure_postgres_pooler(local)
        self.assertNotIn("keepalives", local["OPTIONS"])
        self.assertEqual(local["OPTIONS"]["application_name"], "velaipechu")

        # Brotli pinned in requirements.txt and active in WhiteNoise Compressor
        reqs = (Path(__file__).resolve().parent.parent / "requirements.txt").read_text(encoding="utf-8")
        self.assertIn("Brotli", reqs)
        self.assertTrue(Compressor().use_brotli)

    def test_security_headers_middleware_permissions_policy_and_csp_report_only(self):
        from django.test import override_settings

        res = self.client.get(reverse("home"))
        self.assertEqual(res.status_code, 200)
        self.assertIn("camera=()", res.headers.get("Permissions-Policy", ""))
        self.assertIn("microphone=()", res.headers.get("Permissions-Policy", ""))
        self.assertIn("geolocation=()", res.headers.get("Permissions-Policy", ""))

        # Explicit CSP_REPORT_ONLY attaches Content-Security-Policy-Report-Only cleanly
        with override_settings(CSP_REPORT_ONLY="default-src 'self'; object-src 'none'"):
            r_csp = self.client.get(reverse("home"))
            self.assertEqual(
                r_csp.headers.get("Content-Security-Policy-Report-Only"),
                "default-src 'self'; object-src 'none'",
            )
            # Also survives 304 Not Modified responses cleanly
            r_304 = self.client.get(reverse("home"), HTTP_IF_NONE_MATCH=r_csp.headers["ETag"])
            self.assertEqual(r_304.status_code, 304)
            self.assertIn("camera=()", r_304.headers.get("Permissions-Policy", ""))

        # Empty CSP_REPORT_ONLY omits the header
        with override_settings(CSP_REPORT_ONLY=""):
            r_no_csp = self.client.get(reverse("home"))
            self.assertNotIn("Content-Security-Policy-Report-Only", r_no_csp.headers)

    def test_item_list_unified_article_and_ctc_breadcrumb_schemas_en_and_ta(self):
        import json
        import re

        ld_re = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.DOTALL)

        def _page_graph(url):
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200, url)
            blocks = [json.loads(m) for m in ld_re.findall(res.content.decode("utf-8"))]
            self.assertGreaterEqual(len(blocks), 2, url)
            return blocks[-1]

        # /districts/ emits CollectionPage + BreadcrumbList (without emitting literal "38")
        dist_idx = _page_graph("/districts/?lang=ta")
        dist_idx_types = {node["@type"]: node for node in dist_idx["@graph"]}
        self.assertIn("CollectionPage", dist_idx_types)
        self.assertIn("BreadcrumbList", dist_idx_types)

        # /layoff/news/ and /guides/ emit CollectionPage + ItemList + BreadcrumbList with Tamil URLs
        from pages.guides import GUIDES

        for path, min_items in (
            ("/layoff/news/?lang=ta", 14),
            ("/guides/?lang=ta", len(GUIDES)),
        ):
            g = _page_graph(path)
            types = {node["@type"]: node for node in g["@graph"]}
            self.assertIn("CollectionPage", types, path)
            self.assertIn("ItemList", types, path)
            self.assertIn("BreadcrumbList", types, path)
            self.assertGreaterEqual(types["ItemList"]["numberOfItems"], min_items, path)
            self.assertIn("?lang=ta", types["ItemList"]["itemListElement"][0]["url"], path)

        # /tools/ctc/, /tools/resume/, /layoff/settlement/, /layoff/scam-check/ expose bilingual faq_pairs + FAQPage schema
        for path, min_faqs in (
            ("/tools/ctc/?lang=ta", 3),
            ("/layoff/settlement/?lang=ta", 3),
            ("/layoff/scam-check/?lang=ta", 3),
        ):
            g = _page_graph(path)
            types = {node["@type"]: node for node in g["@graph"]}
            self.assertIn("BreadcrumbList", types, path)
            self.assertIn("WebApplication", types, path)
            self.assertIn("FAQPage", types, path)
            self.assertGreaterEqual(len(types["FAQPage"]["mainEntity"]), min_faqs, path)

        ctc_res = self.client.get("/tools/ctc/?lang=en")
        self.assertEqual(len(ctc_res.context["faq_pairs"]), 3)
        self.assertEqual(len(ctc_res.context["crumbs"]), 2)
        resume_res = self.client.get("/tools/resume/?lang=ta")
        self.assertEqual(len(resume_res.context["faq_pairs"]), 2)
        self.assertIn('"FAQPage"', resume_res.context["page_ld"])
        self.assertIn('"Article"', resume_res.context["page_ld"])

        # Unified article_ld uses publisher @id and +05:30 IST dates on guides and news
        for path, expected_type in (
            ("/layoff/news/tcs-bench-restructuring-employee-guide/?lang=en", "NewsArticle"),
            ("/layoff/guides/forced-resignation-and-pip/?lang=en", "Article"),
            ("/guides/job-scams/?lang=en", "Article"),
        ):
            ag = _page_graph(path)
            anodes = {node["@type"]: node for node in ag["@graph"]}
            self.assertIn(expected_type, anodes, path)
            self.assertIn("#organization", anodes[expected_type]["publisher"]["@id"], path)
            self.assertIn("+05:30", anodes[expected_type]["datePublished"], path)

        # Memoized static data helpers return consistent read-only tuples in EN and TA
        self.assertEqual(len(page_views._all_news_cards("en")), len(page_views._all_news_cards("ta")))
        self.assertGreater(page_views._news_word_count("tcs-bench-restructuring-employee-guide"), 100)
        self.assertEqual(len(page_views._tracker_rows_for_lang("en")), len(page_views._tracker_rows_for_lang("ta")))

    def test_stale_while_error_lkg_serves_real_posts_during_transient_db_blip(self):
        # Warm home -> populates both fresh key (60s) and LKG key (1800s)
        warm = self.client.get(reverse("home"))
        self.assertEqual(warm.status_code, 200)
        expected_count = len(warm.context["posts"])
        self.assertGreater(expected_count, 0)

        # Expire only the fresh 60s key, then simulate a transient DB error
        fresh_key = f"vp:home:posts:{page_views._jr_cache_ver()}"
        cache.delete(fresh_key)
        with patch.object(
            JobRequest.objects, "select_related", side_effect=DatabaseError("brief blip")
        ):
            during_blip = self.client.get(reverse("home"))

        self.assertEqual(during_blip.status_code, 200)
        # Users still see real LKG posts instead of an empty page!
        self.assertEqual(len(during_blip.context["posts"]), expected_count)
        # Fresh cache key stays unset so recovery loads fresh data immediately
        self.assertIsNone(cache.get(fresh_key))
        self.assertTrue(cache.get(page_views.DB_CIRCUIT_BREAKER_KEY))

        # Subsequent request while circuit open serves LKG with 0 DB queries
        with self.assertNumQueries(0):
            while_open = self.client.get(reverse("home"))
        self.assertEqual(len(while_open.context["posts"]), expected_count)

    def test_sitemap_serves_last_known_good_with_zero_db_queries_when_circuit_open(self):
        # Warm sitemap (populates fresh 300s + LKG 3600s)
        first = self.client.get(reverse("sitemap"))
        self.assertEqual(first.status_code, 200)
        self.assertContains(first, "/requests/")

        # Expire fresh sitemap key and open DB circuit breaker
        ver = cache.get("vp:sitemap_ver", 1)
        cache.delete(f"vp:sitemap:{ver}:http:testserver")
        cache.set(page_views.DB_CIRCUIT_BREAKER_KEY, True, 30)

        with self.assertNumQueries(0):
            during_outage = self.client.get(reverse("sitemap"))
        self.assertEqual(during_outage.status_code, 200)
        self.assertEqual(during_outage.content, first.content)

    def test_about_feedback_post_survives_database_error_and_memory_limits_configured(self):
        from django.conf import settings
        from moderation.models import SiteFeedback

        with patch.object(SiteFeedback, "save", side_effect=DatabaseError("db down")):
            res_en = self.client.post(
                reverse("pages:about"),
                {"name": "Kavi", "email": "kavi@example.com", "body": "Helpful site for Salem seekers."},
            )
            self.assertEqual(res_en.status_code, 200)
            self.assertContains(res_en, "Temporarily unable to save your message")
            self.assertTrue(cache.get(page_views.DB_CIRCUIT_BREAKER_KEY))

            cache.clear()
            res_ta = self.client.post(
                reverse("pages:about") + "?lang=ta",
                {"name": "Kavi", "email": "kavi@example.com", "body": "Helpful site for Salem seekers."},
            )
            self.assertEqual(res_ta.status_code, 200)
            self.assertContains(res_ta, "தற்காலிகத் தொழில்நுட்பக் கோளாறு")

        # News detail exposes <=160-char article_meta_desc in EN + TA
        for qs in ("?lang=en", "?lang=ta"):
            art = self.client.get(
                reverse("pages:layoff-news-detail", kwargs={"slug": "tcs-bench-restructuring-employee-guide"}) + qs
            )
            self.assertEqual(art.status_code, 200)
            meta_desc = art.context["article_meta_desc"]
            self.assertTrue(meta_desc)
            self.assertLessEqual(len(meta_desc), 160)

        # Memory caps and LocMemCache capacity tuned for 512 MB Render worker
        self.assertEqual(settings.DATA_UPLOAD_MAX_MEMORY_SIZE, 524288)
        self.assertEqual(settings.FILE_UPLOAD_MAX_MEMORY_SIZE, 524288)
        if "LocMemCache" in settings.CACHES["default"]["BACKEND"]:
            self.assertGreaterEqual(settings.CACHES["default"]["OPTIONS"]["MAX_ENTRIES"], 3000)




