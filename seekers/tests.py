from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from moderation.models import ContentReport
from seekers.models import Comment, JobRequest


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
        post = JobRequest.objects.get(title="Hospital receptionist")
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
        self.assertContains(page, "static/js/thread")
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
        self.assertFalse(JobRequest.objects.filter(title="Any work").exists())
        self.assertContains(response, "processing fee")
        self.assertContains(response, "Remove blocked wording")

        phone = self.client.post(
            reverse("seekers:create"),
            {
                "title": "Shop helper",
                "district": "chennai",
                "category": "shop",
                "description": "Need shop work. Contact 9999945454.",
            },
        )
        self.assertEqual(phone.status_code, 200)
        self.assertFalse(JobRequest.objects.filter(title="Shop helper").exists())
        self.assertContains(phone, "phone number")
        spaced = self.client.post(
            reverse("seekers:create"),
            {
                "title": "Shop helper 98765 43210",
                "district": "chennai",
                "category": "shop",
                "description": "Need shop work. Call 98765-43210 or 09876543210.",
            },
        )
        self.assertEqual(spaced.status_code, 200)
        self.assertFalse(JobRequest.objects.filter(title="Shop helper 98765 43210").exists())
        self.assertContains(spaced, "phone number")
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
        self.assertContains(salem_only, "noindex, follow")
        shop_only = self.client.get(reverse("seekers:list"), {"category": "shop"})
        self.assertContains(shop_only, "max-image-preview:large")
        self.assertNotContains(shop_only, "noindex")
        sitemap = self.client.get("/sitemap.xml")
        self.assertContains(sitemap, "/requests/")
        self.assertContains(sitemap, "salem-shop-role")
        self.assertContains(sitemap, "<lastmod>")
        self.assertContains(sitemap, "/districts/salem/")
        self.assertContains(sitemap, "/districts/chennai/")
        self.assertNotContains(sitemap, "district=salem")
        self.assertNotContains(sitemap, "category=shop")
        self.assertNotContains(sitemap, "district=ariyalur")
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
        self.assertContains(home, "plus-jakarta-sans-latin")
        self.assertContains(home, 'data-lucide="menu"')
        self.assertNotContains(home, "lucide.min.js")
        self.assertNotContains(home, "fonts.googleapis.com")
        self.assertNotContains(home, "fonts.gstatic.com")
        self.assertNotContains(home, "cdn.tailwindcss.com")
        self.assertContains(home, "வேலைPechu")
        self.assertContains(home, "How வேலைPechu Works")
        self.assertNotContains(home, 'class="section-kicker"')
        self.assertContains(home, "Salem shop role")
        self.assertNotContains(home, "/listings/")
        tamil = self.client.get("/?lang=ta")
        self.assertContains(tamil, 'lang="ta"')
        self.assertContains(tamil, "lang=ta")
        self.assertContains(tamil, "anek-tamil-tamil")
        self.assertContains(tamil, "தமிழ்நாட்டின் வேலை &amp; பணிநீக்க உதவித் தளம்.")
        post = JobRequest.objects.get(title="Salem shop role")
        detail = self.client.get(post.get_absolute_url())
        self.assertContains(detail, "DiscussionForumPosting")
        self.assertContains(detail, "BreadcrumbList")
        feed = self.client.get("/feed.xml")
        self.assertEqual(feed.status_code, 200)
        self.assertContains(feed, "Salem shop role")
        self.assertContains(feed, "xml-stylesheet")
        self.assertContains(feed, "/static/rss")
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

    def test_keyword_search_and_infeed_ads(self):
        user = User.objects.create_user("search@example.com", "search@example.com", "A-strong-pass-99", first_name="Kavi")
        JobRequest.objects.create(
            author=user,
            title="Night cashier in Salem",
            district="salem",
            category="shop",
            description="Counter work near the bus stand.",
        )
        JobRequest.objects.create(
            author=user,
            title="Hospital desk in Madurai",
            district="madurai",
            category="hospital",
            description="Front office on day shift.",
        )
        found = self.client.get(reverse("seekers:list"), {"q": "cashier salem"})
        self.assertContains(found, "Night cashier in Salem")
        self.assertNotContains(found, "Hospital desk in Madurai")
        self.assertContains(found, 'name="q"')
        self.assertContains(found, "Night cashier in Salem", html=False)
        self.assertContains(found, 'value="cashier salem"')
        self.assertContains(found, "noindex")
        missed = self.client.get(reverse("seekers:list"), {"q": "welding"})
        self.assertContains(missed, "No requests match these filters.")
        login = self.client.get(reverse("login"))
        self.assertNotContains(login, 'class="ad-slot"')
        privacy = self.client.get("/privacy/")
        self.assertNotContains(privacy, 'class="ad-slot"')
        for index in range(5):
            JobRequest.objects.create(
                author=user,
                title=f"Extra shop role {index}",
                district="erode",
                category="shop",
                description="Packing work.",
            )
        listing = self.client.get(reverse("seekers:list"))
        self.assertNotContains(listing, 'class="ad-slot"')
        home = self.client.get("/")
        self.assertNotContains(home, 'class="ad-slot"')
        self.assertNotContains(home, "ad-placeholder")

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
            "/guides/",
            "/guides/how-this-site-works/",
            "/requests/",
            "/feed/",
            "/feed.xml",
            "/sitemap.xml",
            "/robots.txt",
            "/health/",
            "/accounts/login/",
            "/accounts/register/",
        ]
        for path in routes:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_listings_still_redirect(self):
        self.assertEqual(self.client.get("/listings/").status_code, 301)

    def test_ads_txt_absent_without_client(self):
        self.assertEqual(self.client.get("/ads.txt").status_code, 404)

    @override_settings(ADSENSE_CLIENT="ca-pub-1234567890123456")
    def test_ads_txt_uses_publisher_id(self):
        response = self.client.get("/ads.txt")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "google.com, pub-1234567890123456, DIRECT")
        self.assertNotContains(response, "pub-XXX")


def _make_user(email, name="Asha"):
    return User.objects.create_user(email, email, "A-strong-pass-99", first_name=name)


def _make_post(user, title="Hospital receptionist"):
    return JobRequest.objects.create(
        author=user,
        title=title,
        district="madurai",
        category="hospital",
        description="Two years at a clinic desk in Madurai.",
    )


class HostBlockTests(TestCase):
    def test_whatsapp_and_telegram_hosts_blocked(self):
        user = _make_user("host@example.com")
        for url in (
            "Call me on https://whatsapp.com/send?phone=1",
            "Join https://telegram.me/jobs",
            "Chat https://t.me/tnjobs",
        ):
            post = JobRequest(
                author=user,
                title="Desk role",
                district="madurai",
                category="hospital",
                description=url,
            )
            with self.assertRaises(ValidationError):
                post.full_clean()
        ok = JobRequest(
            author=user,
            title="Desk role",
            district="madurai",
            category="hospital",
            description="I can use WhatsApp at work if the clinic asks. See item.me for notes.",
        )
        ok.full_clean()


class ReportQueueTests(TestCase):
    def test_report_post_and_comment_reach_staff_queue(self):
        asha = _make_user("asha-r@example.com", "Asha")
        bala = _make_user("bala-r@example.com", "Bala")
        post = _make_post(asha)
        comment = Comment.objects.create(job_request=post, author=bala, body="Our clinic may have a desk role.")
        self.client.force_login(bala)
        page = self.client.get(reverse("seekers:report", args=[post.slug]))
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Staff will see this")
        sent = self.client.post(
            reverse("seekers:report", args=[post.slug]),
            {"reason": "scam", "detail": "Asks for a fee."},
        )
        self.assertRedirects(sent, post.get_absolute_url())
        self.assertEqual(ContentReport.objects.filter(job_request=post, comment__isnull=True).count(), 1)
        again = self.client.post(reverse("seekers:report", args=[post.slug]), {"reason": "spam"})
        self.assertRedirects(again, post.get_absolute_url())
        self.assertEqual(ContentReport.objects.filter(job_request=post, comment__isnull=True).count(), 1)
        self.client.force_login(asha)
        own = self.client.get(reverse("seekers:report", args=[post.slug]))
        self.assertRedirects(own, post.get_absolute_url())
        comment_report = self.client.post(
            reverse("seekers:comment-report", args=[comment.pk]),
            {"reason": "abuse"},
        )
        self.assertRedirects(comment_report, post.get_absolute_url())
        self.assertEqual(ContentReport.objects.filter(comment=comment).count(), 1)
        staff = User.objects.create_superuser("staff@example.com", "staff@example.com", "A-strong-pass-99")
        self.client.force_login(staff)
        queue = self.client.get("/admin/moderation/contentreport/")
        self.assertEqual(queue.status_code, 200)
        self.assertContains(queue, "Asks for a fee.")
        self.assertContains(queue, "Open")

    def test_reported_post_can_be_deleted(self):
        asha = _make_user("asha-del@example.com", "Asha")
        bala = _make_user("bala-del@example.com", "Bala")
        post = _make_post(asha)
        comment = Comment.objects.create(job_request=post, author=bala, body="Our clinic may have a desk role.")
        ContentReport.objects.create(reporter=bala, job_request=post, reason="scam")
        ContentReport.objects.create(reporter=asha, job_request=post, comment=comment, reason="abuse")
        self.client.force_login(asha)
        gone = self.client.post(reverse("seekers:delete", args=[post.slug]))
        self.assertRedirects(gone, reverse("seekers:list"))
        self.assertFalse(JobRequest.objects.filter(pk=post.pk).exists())
        self.assertFalse(ContentReport.objects.exists())

    def test_deleting_a_comment_keeps_other_people_replies(self):
        asha = _make_user("asha-keep@example.com", "Asha")
        bala = _make_user("bala-keep@example.com", "Bala")
        post = _make_post(asha)
        parent = Comment.objects.create(job_request=post, author=asha, body="Is a day shift possible?")
        reply = Comment.objects.create(
            job_request=post,
            author=bala,
            parent=parent,
            body="Yes, the clinic desk is a day shift.",
        )
        self.client.force_login(asha)
        deleted = self.client.post(
            reverse("seekers:comment-delete", args=[parent.pk]),
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(deleted.status_code, 200)
        self.assertTrue(deleted.json()["ok"])
        reply.refresh_from_db()
        self.assertIsNone(reply.parent_id)
        self.assertTrue(Comment.objects.filter(pk=reply.pk).exists())
        self.assertFalse(Comment.objects.filter(pk=parent.pk).exists())

    def test_comment_delete_json_unauthenticated_is_401(self):
        asha = _make_user("asha-401@example.com", "Asha")
        post = _make_post(asha)
        comment = Comment.objects.create(job_request=post, author=asha, body="Is a day shift possible?")
        denied = self.client.post(
            reverse("seekers:comment-delete", args=[comment.pk]),
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(denied.status_code, 401)
        self.assertEqual(denied.json()["error"], "auth")
        self.assertTrue(Comment.objects.filter(pk=comment.pk).exists())


class RateLimitTests(TestCase):
    def setUp(self):
        cache.clear()

    @patch.dict("moderation.ratelimit.LIMITS", {"register": (2, 3600)})
    def test_register_is_limited(self):
        extra = {"REMOTE_ADDR": "203.0.113.10"}
        for i in range(2):
            response = self.client.post(
                reverse("register"),
                {
                    "name": f"User{i}",
                    "email": f"rl{i}@example.com",
                    "password1": "A-strong-pass-99",
                    "password2": "A-strong-pass-99",
                },
                **extra,
            )
            self.assertEqual(response.status_code, 302)
            self.client.logout()
        blocked = self.client.post(
            reverse("register"),
            {
                "name": "User2",
                "email": "rl2@example.com",
                "password1": "A-strong-pass-99",
                "password2": "A-strong-pass-99",
            },
            **extra,
        )
        self.assertEqual(blocked.status_code, 200)
        self.assertContains(blocked, "Too many attempts")
        self.assertFalse(User.objects.filter(email="rl2@example.com").exists())

    @patch.dict("moderation.ratelimit.LIMITS", {"post": (1, 3600)})
    def test_posts_are_limited(self):
        user = _make_user("poster@example.com")
        self.client.force_login(user)
        first = self.client.post(
            reverse("seekers:create"),
            {
                "title": "First desk role",
                "district": "madurai",
                "category": "hospital",
                "description": "Day shifts in Madurai.",
            },
        )
        self.assertEqual(first.status_code, 302)
        second = self.client.post(
            reverse("seekers:create"),
            {
                "title": "Second desk role",
                "district": "madurai",
                "category": "hospital",
                "description": "Night shifts in Madurai.",
            },
        )
        self.assertEqual(second.status_code, 200)
        self.assertContains(second, "Too many attempts")
        self.assertEqual(JobRequest.objects.filter(author=user).count(), 1)

    @patch.dict("moderation.ratelimit.LIMITS", {"comment": (1, 600)})
    def test_comments_are_limited(self):
        asha = _make_user("c1@example.com", "Asha")
        bala = _make_user("c2@example.com", "Bala")
        post = _make_post(asha)
        self.client.force_login(bala)
        ok = self.client.post(post.get_absolute_url(), {"body": "First public reply."})
        self.assertEqual(ok.status_code, 302)
        blocked = self.client.post(
            post.get_absolute_url(),
            {"body": "Second public reply."},
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(blocked.status_code, 429)
        self.assertEqual(blocked.json()["error"], "rate")
        self.assertEqual(Comment.objects.filter(job_request=post).count(), 1)

    @patch.dict("moderation.ratelimit.LIMITS", {"poll": (2, 60)})
    def test_thread_poll_is_limited(self):
        user = _make_user("poll@example.com")
        post = _make_post(user)
        extra = {"REMOTE_ADDR": "203.0.113.20"}
        url = reverse("seekers:thread", args=[post.slug])
        self.assertEqual(self.client.get(url, **extra).status_code, 200)
        self.assertEqual(self.client.get(url, **extra).status_code, 200)
        limited = self.client.get(url, **extra)
        self.assertEqual(limited.status_code, 429)

    @patch.dict("moderation.ratelimit.LIMITS", {"login": (2, 900)})
    def test_login_is_limited(self):
        _make_user("login-rl@example.com", "Latha")
        extra = {"REMOTE_ADDR": "203.0.113.30"}
        for _ in range(2):
            response = self.client.post(
                reverse("login"),
                {"username": "login-rl@example.com", "password": "wrong-pass"},
                **extra,
            )
            self.assertEqual(response.status_code, 200)
        blocked = self.client.post(
            reverse("login"),
            {"username": "login-rl@example.com", "password": "A-strong-pass-99"},
            **extra,
        )
        self.assertEqual(blocked.status_code, 200)
        self.assertContains(blocked, "Too many attempts")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_invalid_typing_json_is_400(self):
        user = _make_user("json@example.com")
        post = _make_post(user)
        self.client.force_login(user)
        bad = self.client.post(
            reverse("seekers:typing", args=[post.slug]),
            data="[1, 2]",
            content_type="application/json",
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(bad.json()["error"], "json")

    @patch.dict("moderation.ratelimit.LIMITS", {"poll": (2, 60)})
    def test_forwarded_for_uses_rightmost_ip(self):
        user = _make_user("xff@example.com")
        post = _make_post(user)
        url = reverse("seekers:thread", args=[post.slug])
        self.assertEqual(
            self.client.get(url, HTTP_X_FORWARDED_FOR="198.51.100.1, 203.0.113.40").status_code,
            200,
        )
        self.assertEqual(
            self.client.get(url, HTTP_X_FORWARDED_FOR="198.51.100.2, 203.0.113.40").status_code,
            200,
        )
        limited = self.client.get(url, HTTP_X_FORWARDED_FOR="198.51.100.3, 203.0.113.40")
        self.assertEqual(limited.status_code, 429)


class ThreadPollCacheTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_unchanged_poll_returns_304_until_a_comment_lands(self):
        user = _make_user("etag@example.com")
        post = _make_post(user)
        url = reverse("seekers:thread", args=[post.slug])
        first = self.client.get(url)
        self.assertEqual(first.status_code, 200)
        etag = first["ETag"]
        self.assertTrue(etag)
        self.assertEqual(first["Cache-Control"], "private, no-cache")
        again = self.client.get(url, HTTP_IF_NONE_MATCH=etag)
        self.assertEqual(again.status_code, 304)
        self.assertEqual(again["ETag"], etag)
        Comment.objects.create(job_request=post, author=user, body="A later public reply.")
        changed = self.client.get(url, HTTP_IF_NONE_MATCH=etag)
        self.assertEqual(changed.status_code, 200)
        self.assertEqual(changed.json()["comments"][0]["body"], "A later public reply.")
        self.assertNotEqual(changed["ETag"], etag)

    def test_detail_page_is_private_no_cache(self):
        user = _make_user("cachehdr@example.com")
        post = _make_post(user)
        self.client.force_login(user)
        response = self.client.get(post.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Cache-Control"], "private, no-cache")
        self.assertIn("Cookie", response.get("Vary", ""))

    def test_subsecond_delete_and_recreate_changes_etag(self):
        user = _make_user("subsec@example.com")
        post = _make_post(user)
        first_comment = Comment.objects.create(job_request=post, author=user, body="First reply.")
        url = reverse("seekers:thread", args=[post.slug])
        etag_before = self.client.get(url)["ETag"]
        first_comment.delete()
        Comment.objects.create(job_request=post, author=user, body="Replacement reply.")
        res = self.client.get(url, HTTP_IF_NONE_MATCH=etag_before)
        self.assertEqual(res.status_code, 200)
        self.assertNotEqual(res["ETag"], etag_before)


class PublicNameTests(TestCase):
    def test_blank_display_name_does_not_show_email(self):
        user = User.objects.create_user("hidden@example.com", "hidden@example.com", "A-strong-pass-99", first_name="")
        post = _make_post(user)
        page = self.client.get(post.get_absolute_url())
        self.assertNotContains(page, "hidden@example.com")
        self.assertContains(page, "Member")


class PasswordResetMailTests(TestCase):
    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_reset_mail_uses_velaippechu(self):
        User.objects.create_user("reset@example.com", "reset@example.com", "A-strong-pass-99")
        response = self.client.post(reverse("password_reset"), {"email": "reset@example.com"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("வேலைPechu", mail.outbox[0].subject)
        self.assertIn("வேலைPechu", mail.outbox[0].body)
        self.assertNotIn("Job Search in TN", mail.outbox[0].subject)
        self.assertNotIn("Job Search in TN", mail.outbox[0].body)


class DetailTitleTests(TestCase):
    def test_title_skips_district_already_named(self):
        from pages.seo import title_with_place

        self.assertEqual(
            title_with_place("Hospital receptionist in Madurai", "Madurai", "மதுரை"),
            "Hospital receptionist in Madurai",
        )
        self.assertEqual(
            title_with_place("Hospital receptionist", "Madurai"),
            "Hospital receptionist in Madurai",
        )
        self.assertEqual(
            title_with_place("மதுரை ரிசப்ஷனிஸ்ட்", "மதுரை", "Madurai"),
            "மதுரை ரிசப்ஷனிஸ்ட்",
        )

    def test_detail_tab_does_not_repeat_district(self):
        post = _make_post(_make_user("title@example.com"), title="Hospital receptionist in Madurai")
        page = self.client.get(post.get_absolute_url())
        self.assertContains(page, "<title>Hospital receptionist in Madurai — வேலைPechu</title>", html=False)
        self.assertNotContains(page, "in Madurai in Madurai")
        tamil = self.client.get(post.get_absolute_url(), {"lang": "ta"})
        self.assertContains(tamil, "<title>Hospital receptionist in Madurai — வேலைPechu</title>", html=False)
        self.assertContains(tamil, 'property="og:title" content="Hospital receptionist in Madurai"')
        self.assertNotContains(tamil, "in Madurai in")

    def test_detail_tab_adds_district_when_missing(self):
        post = _make_post(_make_user("place@example.com"), title="Hospital receptionist")
        page = self.client.get(post.get_absolute_url())
        self.assertContains(page, "<title>Hospital receptionist in Madurai — வேலைPechu</title>", html=False)


class SampleDiscussionTests(TestCase):
    def test_anbu_thiyagu_coimbatore_thread_is_public(self):
        post = JobRequest.objects.get(title="Looking for part-time job in Coimbatore")
        self.assertEqual(post.district, "coimbatore")
        self.assertEqual(post.author_name, "Anbu")
        self.assertIn("B.Tech", post.description)
        self.assertIn("part-time", post.description)
        board = self.client.get(reverse("seekers:list"))
        self.assertContains(board, "Looking for part-time job in Coimbatore")
        self.assertContains(board, "Anbu")
        self.assertNotContains(board, "anbu.sample@velaipechu.invalid")
        page = self.client.get(post.get_absolute_url())
        self.assertContains(page, "Anbu")
        self.assertContains(page, "Thiyagu")
        self.assertContains(page, "Hi")
        self.assertNotContains(page, "anbu.sample@velaipechu.invalid")
        self.assertNotContains(page, "thiyagu.sample@velaipechu.invalid")
        comments = list(post.comments.order_by("created_at", "pk"))
        self.assertEqual(len(comments), 2)
        self.assertEqual(comments[0].author.first_name, "Thiyagu")
        self.assertIn("Gandhipuram", comments[0].body)
        self.assertIsNone(comments[0].parent_id)
        self.assertEqual(comments[1].author.first_name, "Anbu")
        self.assertIn("Tally", comments[1].body)
        self.assertEqual(comments[1].parent_id, comments[0].pk)


class SituationAndPostShareTests(TestCase):
    def test_layoff_situation_tag_filter_and_per_post_share_bar(self):
        user = _make_user("layoff-seeker@example.com", "Karthik")
        self.client.force_login(user)
        preset_form = self.client.get(reverse("seekers:create") + "?situation=layoff")
        self.assertEqual(preset_form.status_code, 200)
        self.assertContains(preset_form, 'value="layoff" selected')

        created = self.client.post(
            reverse("seekers:create"),
            {
                "title": "QA Engineer affected by restructuring",
                "district": "chennai",
                "category": "it",
                "situation": "layoff",
                "description": "4 years in API and manual testing in Chennai OMR. Ready to join immediately.",
            },
        )
        post = JobRequest.objects.get(title="QA Engineer affected by restructuring")
        self.assertEqual(post.situation, JobRequest.Situation.LAYOFF)
        self.assertRedirects(created, post.get_absolute_url())

        filtered = self.client.get(reverse("seekers:list"), {"situation": "layoff"})
        self.assertContains(filtered, "QA Engineer affected by restructuring")
        self.assertContains(filtered, "Lost job (Layoff)")
        self.assertNotContains(filtered, "Looking for part-time job in Coimbatore")

        ready = self.client.get(reverse("seekers:list"), {"situation": "ready"})
        self.assertEqual(ready.status_code, 200)
        self.assertContains(ready, "QA Engineer affected by restructuring")
        self.assertContains(ready, 'value="ready" selected')

        detail = self.client.get(post.get_absolute_url())
        self.assertContains(detail, "Share this request")
        self.assertContains(detail, "api.whatsapp.com/send")
        self.assertContains(detail, "linkedin.com/sharing/share-offsite")
        self.assertContains(detail, "static/js/share")

