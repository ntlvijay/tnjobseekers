from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from seekers.models import JobRequest


class JobRequestFlowTests(TestCase):
    def test_anonymous_cannot_open_add_post(self):
        response = self.client.get(reverse("seekers:create"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_register_post_and_comment(self):
        register = self.client.post(
            reverse("register"),
            {
                "name": "Asha",
                "email": "asha@example.com",
                "password1": "A-strong-pass-99",
                "password2": "A-strong-pass-99",
            },
        )
        self.assertEqual(register.status_code, 302)
        created = self.client.post(
            reverse("seekers:create"),
            {
                "title": "Hospital receptionist",
                "district": "madurai",
                "category": "hospital",
                "description": "Two years at a clinic desk. I can work day shifts in Madurai.",
            },
        )
        post = JobRequest.objects.get()
        self.assertRedirects(created, post.get_absolute_url())
        self.assertContains(self.client.get(reverse("seekers:list")), "Hospital receptionist")
        self.assertEqual(self.client.get(post.get_absolute_url()).status_code, 200)

        post.title = "Updated receptionist title"
        post.save()
        post.refresh_from_db()
        self.assertTrue(post.slug.endswith(f"-{post.pk}"))
        self.assertContains(self.client.get(post.get_absolute_url()), "Updated receptionist title")

        other = User.objects.create_user("bala@example.com", "bala@example.com", "B-strong-pass-99", first_name="Bala")
        self.client.force_login(other)
        commented = self.client.post(post.get_absolute_url(), {"body": "Our clinic may have a desk role."})
        self.assertRedirects(commented, post.get_absolute_url())
        self.assertContains(self.client.get(post.get_absolute_url()), "Our clinic may have a desk role.")
        thread = self.client.get(reverse("seekers:thread", args=[post.slug]))
        self.assertEqual(thread.status_code, 200)
        payload = thread.json()
        self.assertEqual(payload["comments"][0]["body"], "Our clinic may have a desk role.")
        self.assertIn("Just now", payload["comments"][0]["created_label"])

        comment_id = payload["comments"][0]["id"]
        nested = self.client.post(post.get_absolute_url(), {"body": "Come to the front desk at 9.", "parent": comment_id})
        self.assertRedirects(nested, post.get_absolute_url())
        tree = self.client.get(reverse("seekers:thread", args=[post.slug])).json()
        self.assertEqual(tree["comments"][0]["replies"][0]["body"], "Come to the front desk at 9.")
        self.assertEqual(tree["comments"][0]["replies"][0]["parent_id"], comment_id)

        reply_id = tree["comments"][0]["replies"][0]["id"]
        grandchild = self.client.post(
            post.get_absolute_url(),
            {"body": "Sit near the window.", "parent": reply_id},
        )
        self.assertRedirects(grandchild, post.get_absolute_url())
        collapsed = self.client.get(reverse("seekers:thread", args=[post.slug])).json()
        self.assertEqual(len(collapsed["comments"][0]["replies"]), 2)
        self.assertEqual(collapsed["comments"][0]["replies"][1]["parent_id"], comment_id)
        self.assertEqual(collapsed["comments"][0]["replies"][1]["body"], "Sit near the window.")

        reacted = self.client.post(
            reverse("seekers:comment-react", args=[comment_id]),
            data='{"emoji": "👍"}',
            content_type="application/json",
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(reacted.status_code, 200)
        self.assertTrue(reacted.json()["reactions"][0]["mine"])
        self.assertEqual(reacted.json()["reactions"][0]["count"], 1)
        toggled = self.client.post(
            reverse("seekers:comment-react", args=[comment_id]),
            data='{"emoji": "👍"}',
            content_type="application/json",
            HTTP_ACCEPT="application/json",
        )
        self.assertFalse(toggled.json()["reactions"][0]["mine"])
        self.assertEqual(toggled.json()["reactions"][0]["count"], 0)
        self.client.post(
            reverse("seekers:comment-react", args=[comment_id]),
            data='{"emoji": "👍"}',
            content_type="application/json",
            HTTP_ACCEPT="application/json",
        )

        self.client.logout()
        denied = self.client.post(
            reverse("seekers:comment-react", args=[comment_id]),
            data='{"emoji": "❤️"}',
            content_type="application/json",
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(denied.status_code, 401)
        self.assertContains(self.client.get(post.get_absolute_url()), "Log in to reply")

        self.client.force_login(other)
        typing = self.client.post(
            reverse("seekers:typing", args=[post.slug]),
            data='{"typing": true}',
            content_type="application/json",
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(typing.status_code, 200)
        asha = User.objects.get(email="asha@example.com")
        self.client.force_login(asha)
        live = self.client.get(reverse("seekers:thread", args=[post.slug])).json()
        self.assertEqual(live["typing"], ["Bala"])
        live_post = self.client.post(
            post.get_absolute_url(),
            {"body": "Thank you."},
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(live_post.status_code, 200)
        self.assertTrue(live_post.json()["ok"])
        self.assertEqual(live_post.json()["comment"]["body"], "Thank you.")
        page = self.client.get(post.get_absolute_url())
        self.assertContains(page, "thread.js")
        self.assertContains(page, "thread-board")
        self.assertContains(page, "is-mine")
        self.assertContains(page, "Thank you.")

    def test_processing_fee_cannot_be_posted(self):
        user = User.objects.create_user("c@example.com", "c@example.com", "C-strong-pass-99", first_name="Cibi")
        self.client.force_login(user)
        response = self.client.post(
            reverse("seekers:create"),
            {
                "title": "Any work",
                "district": "chennai",
                "category": "other",
                "description": "Pay the processing fee and I will join.",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(JobRequest.objects.exists())
        self.assertContains(response, "processing fee")
        self.assertContains(response, "Remove blocked wording")
        self.client.get("/lang/ta/?next=/requests/new/")
        tamil = self.client.post(
            reverse("seekers:create"),
            {
                "title": "Any work",
                "district": "chennai",
                "category": "other",
                "description": "Pay the processing fee and I will join.",
            },
        )
        self.assertContains(tamil, "நீக்குங்கள்")


class AccountAndListTests(TestCase):
    def test_password_pages_and_delete_confirmation(self):
        self.assertEqual(self.client.get(reverse("password_reset")).status_code, 200)
        user = User.objects.create_user("d@example.com", "d@example.com", "D-strong-pass-99", first_name="Devi")
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse("password_change")).status_code, 200)
        post = JobRequest.objects.create(
            author=user,
            title="Factory helper",
            district="erode",
            category="factory",
            description="I can pack goods on a day shift.",
        )
        confirm = self.client.get(reverse("seekers:delete", args=[post.slug]))
        self.assertEqual(confirm.status_code, 200)
        self.assertContains(confirm, "Delete this request?")
        post.refresh_from_db()
        gone = self.client.post(reverse("seekers:delete", args=[post.slug]))
        self.assertRedirects(gone, reverse("seekers:list"))
        self.assertFalse(JobRequest.objects.filter(pk=post.pk).exists())

    def test_request_filter_and_sitemap(self):
        user = User.objects.create_user("e@example.com", "e@example.com", "E-strong-pass-99", first_name="Elan")
        JobRequest.objects.create(
            author=user,
            title="Salem shop role",
            district="salem",
            category="shop",
            description="Counter work in Salem.",
        )
        JobRequest.objects.create(
            author=user,
            title="Chennai IT role",
            district="chennai",
            category="it",
            description="Support work in Chennai.",
        )
        salem = self.client.get(reverse("seekers:list"), {"district": "salem", "category": "shop"})
        self.assertContains(salem, "Salem shop role")
        self.assertNotContains(salem, "Chennai IT role")
        self.assertContains(salem, "noindex")
        salem_only = self.client.get(reverse("seekers:list"), {"district": "salem"})
        self.assertContains(salem_only, "Job requests in Salem")
        self.assertContains(salem_only, "max-image-preview:large")
        self.assertNotContains(salem_only, "noindex")
        sitemap = self.client.get("/sitemap.xml")
        self.assertContains(sitemap, "/requests/")
        self.assertContains(sitemap, "salem-shop-role")
        self.assertContains(sitemap, "<lastmod>")
        self.assertContains(sitemap, "district=salem")
        self.assertContains(sitemap, 'hreflang="ta-IN"')
        self.assertNotContains(sitemap, "/listings/")
        home = self.client.get("/")
        self.assertContains(home, 'rel="canonical"')
        self.assertContains(home, 'hreflang="ta-IN"')
        self.assertContains(home, "application/ld+json")
        self.assertContains(home, "og:image")
        self.assertContains(home, "og-cover.jpg")
        self.assertContains(home, "max-image-preview:large")
        self.assertContains(home, "feed.xml")
        self.assertContains(home, "plus-jakarta-sans-latin.woff2")
        self.assertContains(home, "anek-tamil-tamil.woff2")
        self.assertContains(home, 'data-lucide="menu"')
        self.assertNotContains(home, "lucide.min.js")
        self.assertNotContains(home, "fonts.googleapis.com")
        self.assertNotContains(home, "fonts.gstatic.com")
        self.assertNotContains(home, "cdn.tailwindcss.com")
        self.assertContains(home, "வேலைPechu")
        self.assertContains(home, "How to use this guide")
        self.assertNotContains(home, 'class="section-kicker"')
        self.assertContains(home, "Salem shop role")
        self.assertNotContains(home, "/listings/")
        tamil = self.client.get("/?lang=ta")
        self.assertContains(tamil, 'lang="ta"')
        self.assertContains(tamil, "lang=ta")
        self.assertContains(tamil, "நீங்கள் விரும்பும் பணியைப் பதிவிடுங்கள்")
        post = JobRequest.objects.get(title="Salem shop role")
        detail = self.client.get(post.get_absolute_url())
        self.assertContains(detail, "DiscussionForumPosting")
        self.assertContains(detail, "BreadcrumbList")
        feed = self.client.get("/feed.xml")
        self.assertEqual(feed.status_code, 200)
        self.assertContains(feed, "Salem shop role")
        self.assertContains(feed, "xml-stylesheet")
        self.assertContains(feed, "/static/rss.xsl")
        html_feed = self.client.get("/feed/?lang=en")
        self.assertEqual(html_feed.status_code, 200)
        self.assertContains(html_feed, "Salem shop role")
        self.assertContains(html_feed, "Open XML feed")
        self.assertNotContains(home, "No DMs")
        self.assertNotContains(home, "private messages")
        self.assertNotContains(detail, "No DMs")
        self.assertNotContains(html_feed, "No DMs")
        robots = self.client.get("/robots.txt")
        self.assertContains(robots, "Sitemap:")
        self.assertContains(robots, "Disallow: /accounts/")

    def test_request_posted_date_filter(self):
        user = User.objects.create_user("f@example.com", "f@example.com", "F-strong-pass-99", first_name="Fathima")
        JobRequest.objects.create(
            author=user,
            title="Today factory role",
            district="erode",
            category="factory",
            description="Packing work in Erode.",
        )
        old = JobRequest.objects.create(
            author=user,
            title="Older shop role",
            district="salem",
            category="shop",
            description="Counter work last month.",
        )
        JobRequest.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=10))
        day = self.client.get(reverse("seekers:list"), {"posted": "day"})
        self.assertContains(day, "Today factory role")
        self.assertNotContains(day, "Older shop role")
        self.assertContains(day, 'name="robots" content="noindex, follow"')
        month = self.client.get(reverse("seekers:list"), {"posted": "month"})
        self.assertContains(month, "Today factory role")
        self.assertContains(month, "Older shop role")
        ignored = self.client.get(reverse("seekers:list"), {"posted": "yesterday"})
        self.assertContains(ignored, "Today factory role")
        self.assertContains(ignored, "Older shop role")


class PublicSurfaceTests(TestCase):
    def test_public_routes_render(self):
        routes = [
            "/",
            "/about/",
            "/disclaimer/",
            "/privacy/",
            "/tools/ctc/",
            "/tools/resume/",
            "/requests/",
            "/feed/",
            "/feed.xml",
            "/sitemap.xml",
            "/robots.txt",
            "/ads.txt",
            "/health/",
            "/accounts/login/",
            "/accounts/register/",
        ]
        for path in routes:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_listings_still_redirect(self):
        self.assertEqual(self.client.get("/listings/").status_code, 301)
