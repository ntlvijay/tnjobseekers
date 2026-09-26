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

        other = User.objects.create_user("bala@example.com", "bala@example.com", "B-strong-pass-99")
        self.client.force_login(other)
        commented = self.client.post(post.get_absolute_url(), {"body": "Our clinic may have a desk role."})
        self.assertRedirects(commented, post.get_absolute_url())
        self.assertContains(self.client.get(post.get_absolute_url()), "Our clinic may have a desk role.")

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
        sitemap = self.client.get("/sitemap.xml")
        self.assertContains(sitemap, "/requests/")
        self.assertContains(sitemap, "salem-shop-role")
        self.assertContains(sitemap, "<lastmod>")
        self.assertNotContains(sitemap, "/listings/")
        home = self.client.get("/")
        self.assertContains(home, 'rel="canonical"')
        self.assertContains(home, "application/ld+json")
        self.assertContains(home, "Salem shop role")
        self.assertNotContains(home, "/listings/")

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
