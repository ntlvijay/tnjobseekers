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

