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
        self.assertContains(home, "youtube.com/shorts/5ZPl5d6krZQ")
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
