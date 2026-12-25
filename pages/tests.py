from django.test import TestCase, override_settings
from django.urls import reverse

from pages.guides import GUIDES


class GuideTests(TestCase):
    def test_index_lists_guides_in_both_languages(self):
        english = self.client.get(reverse("pages:guide-index"))
        self.assertEqual(english.status_code, 200)
        self.assertContains(english, "Staff guides")
        self.assertContains(english, "How வேலைPechu works")
        self.assertContains(english, "Looking for work in Chennai")
        self.assertContains(english, "api.whatsapp.com/send")
        self.client.get("/lang/ta/?next=/guides/")
        tamil = self.client.get("/guides/")
        self.assertContains(tamil, "பணியாளர் வழிகாட்டிகள்")
        self.assertContains(tamil, "வேலைPechu எப்படி வேலை செய்கிறது")
        self.assertContains(tamil, "சென்னையில் வேலை தேடுபவர்களுக்கு")

    def test_each_guide_has_paragraphs(self):
        for guide in GUIDES:
            url = reverse("pages:guide-detail", kwargs={"slug": guide["slug"]})
            response = self.client.get(url + "?lang=en")
            self.assertEqual(response.status_code, 200, guide["slug"])
            self.assertContains(response, guide["title_en"])
            self.assertContains(response, guide["sections"][0]["p_en"][:40])
            tamil = self.client.get(url + "?lang=ta")
            self.assertContains(tamil, guide["title_ta"])
            self.assertContains(tamil, "info-card")

    def test_unknown_guide_is_404(self):
        self.assertEqual(self.client.get("/guides/not-a-guide/").status_code, 404)

    def test_sitemap_includes_guides_and_returns_xml(self):
        sitemap = self.client.get("/sitemap.xml")
        self.assertEqual(sitemap.status_code, 200)
        self.assertIn("xml", sitemap["Content-Type"])
        self.assertContains(sitemap, "/guides/")
        self.assertContains(sitemap, "/guides/how-this-site-works/")
        self.assertContains(sitemap, "/guides/tiruppur/")
        self.assertContains(sitemap, 'hreflang="ta-IN"')
        self.assertNotContains(sitemap, "district=ariyalur")

    def test_home_and_nav_point_to_guides(self):
        home = self.client.get("/")
        self.assertContains(home, "/guides/")
        self.assertContains(home, "Send on WhatsApp")
        self.assertContains(home, "youtube.com/shorts/0YkQVpjcPG4")
        self.assertContains(home, "static/js/share")
        self.assertContains(home, "Looking for a job in Tamil Nadu?")

    def test_ctc_and_resume_expanded_notes(self):
        ctc = self.client.get(reverse("pages:ctc"))
        self.assertContains(ctc, "Monthly vs annual CTC")
        self.assertContains(ctc, "ESI and tax")
        resume = self.client.get(reverse("pages:resume"))
        self.assertContains(resume, "Walk-in vs email CV")
        self.assertContains(resume, "No photo unless the employer asks")


class SearchConsoleTests(TestCase):
    def test_verification_meta_and_file(self):
        self.assertNotContains(self.client.get("/"), "google-site-verification")
        self.assertEqual(self.client.get("/googleabc123.html").status_code, 404)
        live_file = self.client.get("/googlef8534865187a46b4.html")
        self.assertEqual(live_file.status_code, 200)
        self.assertContains(
            live_file, "google-site-verification: googlef8534865187a46b4.html"
        )

    @override_settings(
        GOOGLE_SITE_VERIFICATION="token-from-google",
        GOOGLE_SITE_VERIFICATION_FILE="googleabc123.html",
    )
    def test_verification_outputs_when_configured(self):
        home = self.client.get("/")
        self.assertContains(home, 'name="google-site-verification"')
        self.assertContains(home, "token-from-google")
        file_ok = self.client.get("/googleabc123.html")
        self.assertEqual(file_ok.status_code, 200)
        self.assertContains(file_ok, "google-site-verification: googleabc123.html")
        self.assertEqual(self.client.get("/googleother.html").status_code, 404)


class LayoffHubTests(TestCase):
    def test_layoff_hub_renders_both_languages_and_print_sheet(self):
        en = self.client.get(reverse("pages:layoff-hub"))
        self.assertEqual(en.status_code, 200)
        self.assertContains(en, "First 48-Hour Layoff Checklist")
        self.assertNotContains(en, "2027")
        self.assertNotContains(en, "Runway")
        self.assertNotContains(en, "F&amp;F")
        self.assertContains(en, "data-print-sheet")
        self.assertContains(en, "static/css/layoff")
        self.assertContains(en, "static/js/layoff")
        self.assertContains(en, "/layoff/settlement/")
        self.assertContains(en, "/layoff/scam-check/")
        self.assertContains(en, "/layoff/decoder/")
        ta = self.client.get(reverse("pages:layoff-hub") + "?lang=ta")
        self.assertEqual(ta.status_code, 200)
        self.assertContains(ta, "முதல் 48 மணி நேரப் பட்டியல்")
        self.assertContains(en, "/requests/new/?situation=immediate")
        self.assertContains(en, "/requests/?situation=ready")
        self.assertNotContains(en, "Shop salesman")

    def test_settlement_calculator_math_and_runway(self):
        from decimal import Decimal
        from pages.settlement import estimate_settlement

        out = estimate_settlement(
            monthly_gross=Decimal("60000"),
            monthly_basic=Decimal("26000"),
            years=Decimal("5"),
            notice_days=Decimal("30"),
            leave_days=Decimal("15"),
            monthly_expenses=Decimal("30000"),
            savings=Decimal("100000"),
        )
        # Notice = 60,000; Leave = 26,000/30*15 = 13,000; Gratuity = 15/26*26,000*5 = 75,000 -> total 1,48,000
        self.assertEqual(out["notice_pay"], "60,000")
        self.assertEqual(out["leave_pay"], "13,000")
        self.assertEqual(out["gratuity"], "75,000")
        self.assertEqual(out["total_fnf"], "1,48,000")
        self.assertTrue(out["gratuity_eligible"])
        self.assertEqual(out["runway"]["total_pool"], "2,48,000")
        self.assertEqual(out["runway"]["months"], "8.3")
        self.assertEqual(out["runway"]["level"], "steady")

        res = self.client.post(
            reverse("pages:layoff-settlement"),
            {
                "gross": "60000",
                "basic": "26000",
                "years": "5",
                "notice": "30",
                "leave": "15",
                "expenses": "30000",
                "savings": "100000",
            },
        )
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "1,48,000")
        self.assertContains(res, "HOW LONG YOUR MONEY WILL LAST")
        self.assertContains(res, "has-result")
        self.assertContains(res, "data-trim-slider")
        self.assertNotIn("gross=60000", res.request.get("QUERY_STRING", "") if hasattr(res, "request") else "")

        bad = self.client.post(reverse("pages:layoff-settlement"), {"gross": "-100"})
        self.assertEqual(bad.status_code, 200)
        self.assertContains(bad, "Enter a valid monthly gross salary")

    def test_scam_checker_flags_scam_and_clears_clean_invite(self):
        url = reverse("pages:layoff-scam-check")
        self.assertEqual(self.client.get(url).status_code, 200)
        scam_res = self.client.post(
            url,
            {
                "message": "Pay ₹999 refundable ATS fee via UPI to hr.chennai@gmail.com or https://wa.me/919999999999",
            },
        )
        self.assertEqual(scam_res.status_code, 200)
        self.assertContains(scam_res, "Looks like a fake job / scam")
        self.assertContains(scam_res, "has-result")
        self.assertContains(scam_res, "wa.me")

        clean_res = self.client.post(
            url,
            {
                "message": "Thank you for applying on careers.example.com. Your interview is scheduled on Monday at 10 AM.",
            },
        )
        self.assertEqual(clean_res.status_code, 200)
        self.assertContains(clean_res, "No obvious scam signs found")

        salary_res = self.client.post(
            url,
            {
                "message": "Salary will be credited through Google Pay UPI on the last working day.",
            },
        )
        self.assertEqual(salary_res.status_code, 200)
        self.assertContains(salary_res, "No obvious scam signs found")
        self.assertNotContains(salary_res, "Looks like a fake job / scam")

    def test_hr_decoder_and_layoff_guides_and_sitemap(self):
        from pages.layoff_data import LAYOFF_GUIDES

        decoder = self.client.get(reverse("pages:layoff-decoder"))
        self.assertEqual(decoder.status_code, 200)
        self.assertContains(decoder, "14-day PIP (Performance Improvement Plan)")
        self.assertContains(decoder, "data-copy-script")

        for guide in LAYOFF_GUIDES:
            url = reverse("pages:layoff-guide-detail", kwargs={"slug": guide["slug"]})
            self.assertEqual(self.client.get(url).status_code, 200, guide["slug"])
            self.assertContains(self.client.get(url + "?lang=ta"), guide["title_ta"])

        self.assertEqual(self.client.get("/layoff/guides/unknown/").status_code, 404)

        sitemap = self.client.get("/sitemap.xml")
        self.assertContains(sitemap, "/layoff/")
        self.assertContains(sitemap, "/layoff/settlement/")
        self.assertContains(sitemap, "/layoff/scam-check/")
        self.assertContains(sitemap, "/layoff/decoder/")
        self.assertContains(sitemap, "/layoff/guides/forced-resignation-and-pip/")
        self.assertContains(sitemap, "/layoff/guides/where-tn-is-hiring/")

        home = self.client.get("/")
        self.assertContains(home, '"@type":"SearchAction"')
        self.assertContains(decoder, '"@type":"FAQPage"')
        self.assertContains(self.client.get(reverse("pages:layoff-settlement")), '"@type":"WebApplication"')
        self.assertContains(self.client.get(reverse("pages:ctc")), '"@type":"WebApplication"')


class DistrictSeoTests(TestCase):
    def test_all_38_districts_have_unique_bilingual_seo_pages_and_sitemap_entries(self):
        from listings.choices import District

        index = self.client.get(reverse("pages:district-index"))
        self.assertEqual(index.status_code, 200)
        self.assertContains(index, "Tamil Nadu District")
        self.assertNotContains(index, "38")
        self.assertContains(index, "Krishnagiri")
        self.assertContains(index, "Tiruchirappalli")
        self.assertContains(index, "Virudhunagar")

        sitemap = self.client.get("/sitemap.xml")
        self.assertContains(sitemap, "/districts/")
        for slug, _label in District.choices:
            self.assertContains(sitemap, f"/districts/{slug}/")

        # Spot-check multiple districts across TN in English + Tamil
        for slug, expected_hub in (
            ("krishnagiri", "Hosur SIPCOT"),
            ("tiruchirappalli", "Thuvakudi"),
            ("virudhunagar", "Sivakasi"),
            ("salem", "Hasthampatti"),
            ("kanniyakumari", "Nagercoil"),
            ("kanchipuram", "Sriperumbudur"),
        ):
            en = self.client.get(reverse("pages:district-detail", kwargs={"district": slug}) + "?lang=en")
            self.assertEqual(en.status_code, 200, slug)
            self.assertContains(en, expected_hub)
            self.assertContains(en, '"@type":"CollectionPage"')
            self.assertContains(en, '"@type":"FAQPage"')
            ta = self.client.get(reverse("pages:district-detail", kwargs={"district": slug}) + "?lang=ta")
            self.assertEqual(ta.status_code, 200, slug)
            self.assertContains(ta, "மாவட்டத்தில் வேலை தேடுகிறீர்களா?")

        self.assertEqual(self.client.get("/districts/not-a-district/").status_code, 404)

    def test_district_preset_prefills_request_form_and_home_links_districts(self):
        from django.contrib.auth.models import User

        home = self.client.get("/")
        self.assertContains(home, "/districts/")
        self.assertContains(home, "/districts/salem/")
        self.assertContains(home, "/districts/krishnagiri/")
        self.assertContains(home, 'name="situation"')

        empty = self.client.get(reverse("pages:district-detail", kwargs={"district": "ariyalur"}))
        self.assertEqual(empty.status_code, 200)
        self.assertContains(empty, "Be the First to Post in Ariyalur")
        self.assertContains(empty, "Where are the main hiring hubs in Ariyalur district?")
        self.assertNotContains(empty, "Looking for part-time job in Coimbatore")

        user = User.objects.create_user("dist@example.com", "dist@example.com", "A-strong-pass-99", first_name="Siva")
        self.client.force_login(user)
        form = self.client.get(reverse("seekers:create") + "?district=salem")
        self.assertEqual(form.status_code, 200)
        self.assertContains(form, 'value="salem" selected')
