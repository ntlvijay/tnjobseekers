from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from listings.choices import District
from listings.models import WalkIn
from moderation.models import BlockedPhrase
from pages.ctc import estimate_annual_ctc


def make_listing(**overrides):
    data = {
        "title": "Warehouse assistant",
        "company_name": "South Mill",
        "district": "chennai",
        "city_text": "Ambattur",
        "category": "factory",
        "listing_type": "walk_in",
        "apply_url": "https://careers.example.com/job/1",
        "walk_in_date": timezone.localdate(),
        "last_verified": timezone.localdate(),
        "is_published": True,
        "source_name": "company careers",
        "notes_ta": "",
        "notes_en": "",
    }
    data.update(overrides)
    listing = WalkIn(**data)
    listing.save()
    return listing


class PublicPageTests(TestCase):
    def test_home_returns_200_and_listings_redirect(self):
        home = self.client.get("/")
        index = self.client.get("/listings/")
        self.assertEqual(home.status_code, 200)
        self.assertEqual(index.status_code, 301)
        self.assertEqual(index["Location"], "/requests/")
        self.assertContains(home, "Recent job requests")
        health = self.client.get("/health/")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.content, b"ok")
        self.assertNotContains(home, "Company openings")

    def test_listing_detail_redirects_to_requests(self):
        hidden = make_listing(title="Hidden Draft Role", is_published=False)
        response = self.client.get(hidden.get_absolute_url())
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "/requests/")

    def test_disclaimer_strip_on_home(self):
        response = self.client.get("/")
        text = response.content.decode()
        self.assertIn("Never pay", text)
        self.assertGreaterEqual(text.count("Never pay anyone for a job"), 2)
        self.assertIn('lang="en"', text)
        self.assertNotIn("வேலைக்கு யாருக்கும் பணம்", text)

    def test_header_menu_and_language_toggle(self):
        home = self.client.get("/")
        self.assertContains(home, "js/header-nav")
        self.assertContains(home, 'aria-label="Language"')
        self.assertContains(home, 'data-lucide="menu"')
        self.assertContains(home, 'aria-label="Menu"')
        self.assertContains(home, 'class="nav-drawer"')
        self.assertContains(home, 'class="nav-desktop"')
        self.assertContains(home, "Post a Job Request")
        self.client.get("/lang/ta/?next=/")
        tamil = self.client.get("/")
        self.assertContains(tamil, 'aria-label="மொழி"')
        self.assertContains(tamil, 'aria-label="மெனு"')
        self.assertContains(tamil, 'data-lucide="menu"')
        self.assertContains(tamil, "வேலைத் தேவை பதிவிடு")
        self.assertNotContains(tamil, 'aria-label="Language"')

    def test_tamil_switch(self):
        switched = self.client.get("/lang/ta/?next=/")
        self.assertEqual(switched.status_code, 302)
        self.assertEqual(switched.cookies["tn_lang"].value, "ta")
        home = self.client.get("/")
        self.assertContains(home, "பணம்")
        self.assertContains(home, 'lang="ta"')
        self.assertContains(home, "வேலைPechu")
        self.assertContains(home, ">பொறுப்புத் துறப்பு</a>")
        ticker = home.content.decode().split('class="ticker-more"', 1)[1][:180]
        self.assertIn("பொறுப்புத் துறப்பு", ticker)
        self.assertNotIn("முழுப்", ticker)
        back = self.client.get("/lang/en/?next=/about/")
        self.assertEqual(back.status_code, 302)
        self.assertEqual(back["Location"], "/about/")
        about = self.client.get("/about/")
        self.assertContains(about, "About வேலைPechu")
        self.assertContains(about, 'lang="en"')
        blocked = self.client.get("/lang/ta/?next=https://evil.example/")
        self.assertEqual(blocked.status_code, 302)
        self.assertEqual(blocked["Location"], "/")
        proto = self.client.get("/lang/ta/?next=//evil.example/")
        self.assertEqual(proto["Location"], "/")

    def test_about_and_privacy_describe_accounts(self):
        about = self.client.get("/about/")
        self.assertContains(about, "create an account")
        self.assertContains(about, "Velaipechu is an independent")
        self.assertNotContains(about, "Job Search in TN")
        self.assertNotContains(about, "no public registration")
        privacy = self.client.get("/privacy/")
        self.assertContains(privacy, "we store only your display name and email address")
        self.assertNotContains(privacy, "stores no job-seeker")
        self.client.get("/lang/ta/?next=/about/")
        tamil = self.client.get("/about/")
        self.assertContains(tamil, "கணக்கு தொடங்கி")
        self.assertNotContains(tamil, "கணக்கு தொடங்க முடியாது")

    def test_about_write_to_us_is_staff_only(self):
        from django.contrib.auth.models import User
        from django.core.cache import cache
        from django.urls import reverse

        from moderation.models import SiteFeedback

        cache.clear()
        about = self.client.get("/about/")
        self.assertContains(about, "Contact Us")
        self.assertContains(about, "only our team reads it")
        sent = self.client.post(
            "/about/",
            {
                "name": "Kavi",
                "email": "kavi@example.com",
                "body": "Please add a Coimbatore filter hint on home.",
            },
            follow=True,
        )
        self.assertContains(sent, "Staff will read this")
        self.assertEqual(SiteFeedback.objects.count(), 1)
        note = SiteFeedback.objects.get()
        self.assertEqual(note.email, "kavi@example.com")
        public = self.client.get("/about/")
        self.assertNotContains(public, "Coimbatore filter hint")
        self.assertEqual(self.client.get("/admin/moderation/sitefeedback/").status_code, 302)
        staff = User.objects.create_superuser("staff-fb@example.com", "staff-fb@example.com", "A-strong-pass-99")
        self.client.force_login(staff)
        queue = self.client.get("/admin/moderation/sitefeedback/")
        self.assertEqual(queue.status_code, 200)
        self.assertContains(queue, "Coimbatore filter hint")
        trap = self.client.post(
            "/about/",
            {
                "name": "Bot",
                "email": "bot@example.com",
                "body": "Please ignore this automated note.",
                "website": "https://spam.example",
            },
        )
        self.assertEqual(trap.status_code, 302)
        self.assertEqual(SiteFeedback.objects.count(), 1)

    def test_lang_rejects_external_next(self):
        response = self.client.get("/lang/en/?next=https://evil.example")
        self.assertEqual(response["Location"], "/")

    @override_settings(ADSENSE_CLIENT="", DEBUG=True)
    def test_ads_script_absent_when_client_empty(self):
        response = self.client.get("/")
        self.assertNotContains(response, "adsbygoogle")
        self.assertNotContains(response, "Advertisement")
        self.assertNotContains(response, "ad-placeholder")
        self.assertNotContains(response, 'class="ad-slot"')

    @override_settings(
        DEBUG=False,
        ADSENSE_CLIENT="ca-pub-1234567890123456",
        ADSENSE_SLOT_HEADER="111",
        ADSENSE_SLOT_FEED="222",
        ADSENSE_SLOT_FOOTER="333",
    )
    def test_real_ads_render_when_configured(self):
        home = self.client.get("/")
        self.assertContains(home, "adsbygoogle")
        self.assertContains(home, 'data-ad-slot="111"')
        self.assertContains(home, 'data-ad-slot="333"')
        self.assertNotContains(home, "ad-placeholder")
        login = self.client.get(reverse("login"))
        self.assertNotContains(login, 'class="ad-slot"')

    def test_example_seed_stays_unpublished(self):
        examples = WalkIn.objects.filter(title__startswith="EXAMPLE")
        self.assertEqual(examples.count(), 5)
        self.assertFalse(examples.filter(is_published=True).exists())
        self.assertNotContains(self.client.get("/"), "EXAMPLE")


class WalkInRuleTests(TestCase):
    def test_processing_fee_cannot_be_saved_published(self):
        listing = WalkIn(
            title="Office helper",
            company_name="North Store",
            district="salem",
            city_text="Hasthampatti",
            category="shop",
            listing_type="career_page",
            apply_url="https://careers.example.com/job/1",
            last_verified=timezone.localdate(),
            is_published=True,
            notes_en="There is a processing fee before the interview.",
        )
        with self.assertRaises(ValidationError):
            listing.full_clean()

    def test_whatsapp_url_cannot_publish(self):
        listing = WalkIn(
            title="Clean title",
            company_name="Example Co",
            district="madurai",
            city_text="Anna Nagar",
            category="other",
            listing_type="career_page",
            apply_url="https://wa.me/919999999999",
            last_verified=timezone.localdate(),
            is_published=True,
        )
        with self.assertRaises(ValidationError):
            listing.full_clean()

    def test_clean_https_career_page_can_publish(self):
        listing = make_listing(
            title="Clean title",
            apply_url="https://careers.example.com/job/1",
            is_published=True,
        )
        self.assertTrue(listing.is_published)
        self.assertTrue(listing.slug.endswith(f"-{listing.pk}"))
        self.assertEqual(self.client.get(listing.get_absolute_url()).status_code, 301)

    def test_last_verified_31_days_ago_excluded(self):
        old = make_listing(
            title="Old Notice Alpha",
            last_verified=timezone.localdate() - timedelta(days=31),
        )
        self.assertFalse(WalkIn.objects.public().filter(pk=old.pk).exists())
        self.assertEqual(self.client.get("/listings/").status_code, 301)

    def test_google_maps_url_cannot_publish(self):
        listing = WalkIn(
            title="Map link",
            company_name="Example Co",
            district="erode",
            city_text="Brough Road",
            category="shop",
            listing_type="walk_in",
            apply_url="https://www.google.com/maps/place/example",
            last_verified=timezone.localdate(),
            is_published=True,
        )
        with self.assertRaises(ValidationError):
            listing.full_clean()

    def test_flagged_phrase_needs_review_before_publish(self):
        self.assertTrue(
            BlockedPhrase.objects.filter(phrase="telegram only", severity="flag").exists()
        )
        listing = WalkIn(
            title="Shift helper",
            company_name="Example Co",
            district="vellore",
            city_text="Katpadi",
            category="bpo",
            listing_type="career_page",
            apply_url="https://careers.example.com/job/9",
            last_verified=timezone.localdate(),
            is_published=True,
            notes_en="Updates are telegram only for this drive.",
            reviewed_ok=False,
        )
        with self.assertRaises(ValidationError):
            listing.full_clean()
        listing.reviewed_ok = True
        listing.full_clean()

    def test_flag_stale_listings_command(self):
        stale = make_listing(
            title="Very Old Drive",
            last_verified=timezone.localdate() - timedelta(days=31),
        )
        recent = make_listing(
            title="Two Week Drive",
            last_verified=timezone.localdate() - timedelta(days=20),
        )
        call_command("flag_stale_listings")
        stale.refresh_from_db()
        recent.refresh_from_db()
        self.assertFalse(stale.is_published)
        self.assertTrue(recent.is_published)

    def test_thirty_eight_districts(self):
        self.assertEqual(len(District.choices), 38)


class ToolTests(TestCase):
    def test_ctc_estimate(self):
        response = self.client.get(reverse("pages:ctc"), {"ctc": "360000", "pf": "12"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Annual CTC")
        self.assertContains(response, "Indicative estimate only")
        self.assertContains(response, "employer PF")
        self.assertContains(response, "28,200")
        self.assertNotContains(response, "Monthly CTC (INR)")
        self.assertNotContains(response, "Annual Variable Bonus")
        self.assertNotContains(response, "This looks like a monthly CTC")

    def test_ctc_fixed_and_variable(self):
        response = self.client.get(
            reverse("pages:ctc"),
            {"ctc": "6,00,000", "fixed": "480000", "variable": "120000", "pf": "12"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "37,600")
        self.assertContains(response, "If variable bonus is paid in full")
        self.assertContains(response, "4,51,200")
        self.assertContains(response, "5,71,200")
        self.assertContains(response, "Annual Variable Bonus")
        self.assertContains(response, "₹1,20,000")

    def test_ctc_split_mismatch(self):
        response = self.client.get(
            reverse("pages:ctc"),
            {"ctc": "600000", "fixed": "400000", "variable": "300000"},
        )
        self.assertContains(response, "Fixed plus variable should equal annual CTC")

    def test_ctc_monthly_looking_amount(self):
        response = self.client.get(reverse("pages:ctc"), {"ctc": "30000", "pf": "12"})
        self.assertContains(response, "This looks like a monthly CTC")
        self.assertContains(response, "2,500")

    def test_ctc_tamil_errors_and_lang(self):
        mismatch = self.client.get(
            reverse("pages:ctc"),
            {"ctc": "600000", "fixed": "400000", "variable": "300000", "lang": "ta"},
        )
        self.assertContains(
            mismatch,
            "நிலையான ஊதியம் + மாறும் ஊதியம் ஆண்டு CTC-க்குச் சமமாக இருக்க வேண்டும்.",
        )
        self.assertContains(mismatch, 'name="lang"')
        self.assertContains(mismatch, 'value="ta"')
        pf_high = self.client.get(
            reverse("pages:ctc"),
            {"ctc": "360000", "pf": "41", "lang": "ta"},
        )
        self.assertContains(pf_high, "PF சதவீதம் 0 முதல் 40 வரை மட்டுமே இருக்க வேண்டும்.")

    def test_ctc_pf_bounds(self):
        high = self.client.get(reverse("pages:ctc"), {"ctc": "360000", "pf": "41"})
        self.assertContains(high, "PF percent must be from 0 to 40")
        zero = self.client.get(reverse("pages:ctc"), {"ctc": "360000", "pf": "0"})
        self.assertContains(zero, "30,000")
        self.assertNotContains(zero, "PF percent must be from 0 to 40")

    def test_ctc_math_helper(self):
        result = estimate_annual_ctc(Decimal("360000"))
        self.assertEqual(result["monthly_in_hand"], Decimal("28200"))
        self.assertFalse(result["looks_monthly"])
        split = estimate_annual_ctc(
            Decimal("600000"),
            variable=Decimal("120000"),
        )
        self.assertEqual(split["fixed"], Decimal("480000"))
        self.assertEqual(split["monthly_in_hand"], Decimal("37600"))
        # Sept 2026 S.O. 5109(E) Rs 25,000 EPFO ceiling -> Rs 3,000/month mandatory employee PF
        capped = estimate_annual_ctc(Decimal("1200000"))
        self.assertEqual(capped["basic_guess"], Decimal("25000"))
        self.assertEqual(capped["employee_pf"], Decimal("3000"))
        monthly = estimate_annual_ctc(Decimal("30000"))
        self.assertTrue(monthly["looks_monthly"])

    def test_resume_checklist(self):
        response = self.client.get("/tools/resume/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No photo unless the employer asks")
        self.assertNotContains(response, "போலி")


class PublicHostTests(TestCase):
    def test_velaipechu_hosts_are_allowed(self):
        self.assertIn("velaipechu.com", settings.ALLOWED_HOSTS)
        self.assertIn("www.velaipechu.com", settings.ALLOWED_HOSTS)
        self.assertIn("tnjobseekers.onrender.com", settings.ALLOWED_HOSTS)
        self.assertIn("https://velaipechu.com", settings.CSRF_TRUSTED_ORIGINS)
        self.assertIn("https://www.velaipechu.com", settings.CSRF_TRUSTED_ORIGINS)

    def test_home_accepts_custom_domain_host(self):
        response = self.client.get("/", HTTP_HOST="velaipechu.com")
        self.assertEqual(response.status_code, 200)
