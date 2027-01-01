from django.test import TestCase, override_settings
from django.urls import reverse

from pages.guides import GUIDES


class GuideTests(TestCase):
    def test_index_lists_guides_in_both_languages(self):
        english = self.client.get(reverse("pages:guide-index"))
        self.assertEqual(english.status_code, 200)
        self.assertContains(english, "Career &amp; Safety Guides")
        self.assertContains(english, "How வேலைPechu works")
        self.assertContains(english, "Job scam checklist")
        self.assertContains(english, "api.whatsapp.com/send")
        self.client.get("/lang/ta/?next=/guides/")
        tamil = self.client.get("/guides/")
        self.assertContains(tamil, "வேலைத் தேடல் &amp; பாதுகாப்பு வழிகாட்டிகள்")
        self.assertContains(tamil, "வேலைPechu எப்படி வேலை செய்கிறது")
        self.assertContains(tamil, "தமிழ்நாடு வேலை மோசடி தடுப்புச் சரிபார்ப்பு")

    def test_each_guide_has_paragraphs_and_schema(self):
        from django.utils.html import escape

        for guide in GUIDES:
            url = reverse("pages:guide-detail", kwargs={"slug": guide["slug"]})
            response = self.client.get(url + "?lang=en")
            self.assertEqual(response.status_code, 200, guide["slug"])
            self.assertContains(response, guide["title_en"])
            self.assertContains(response, escape(guide["sections"][0]["p_en"][:40]))
            self.assertContains(response, '"@type":"Article"')
            self.assertContains(response, '"@type":"BreadcrumbList"')
            tamil = self.client.get(url + "?lang=ta")
            self.assertContains(tamil, guide["title_ta"])
            self.assertContains(tamil, "vp-article-surface")

    def test_legacy_city_guides_301_redirect_to_district_pages(self):
        for slug in ("chennai", "coimbatore", "madurai", "tiruppur"):
            en_res = self.client.get(f"/guides/{slug}/?lang=en")
            self.assertEqual(en_res.status_code, 301)
            self.assertEqual(en_res["Location"], f"/districts/{slug}/")
            ta_res = self.client.get(f"/guides/{slug}/?lang=ta")
            self.assertEqual(ta_res.status_code, 301)
            self.assertEqual(ta_res["Location"], f"/districts/{slug}/?lang=ta")

    def test_unknown_guide_is_404(self):
        self.assertEqual(self.client.get("/guides/not-a-guide/").status_code, 404)

    def test_sitemap_includes_guides_and_prunes_duplicates(self):
        import xml.etree.ElementTree as ET

        sitemap = self.client.get("/sitemap.xml")
        self.assertEqual(sitemap.status_code, 200)
        self.assertIn("xml", sitemap["Content-Type"])
        self.assertContains(sitemap, "/guides/")
        self.assertContains(sitemap, "/guides/how-this-site-works/")
        self.assertContains(sitemap, "/guides/job-scams/")
        self.assertContains(sitemap, "/districts/tiruppur/")
        self.assertContains(sitemap, 'hreflang="ta-IN"')
        # Pruned low-value / duplicate URLs stay out of sitemap
        self.assertNotContains(sitemap, "/guides/tiruppur/")
        self.assertNotContains(sitemap, "/feed/")
        self.assertNotContains(sitemap, "district=ariyalur")
        self.assertNotContains(sitemap, "/about/?lang=ta</loc>")

        # Every URL in sitemap.xml has a non-empty <lastmod>
        root = ET.fromstring(sitemap.content)
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        for url_el in root.findall("sm:url", ns):
            lm = url_el.find("sm:lastmod", ns)
            self.assertIsNotNone(lm)
            self.assertTrue(bool((lm.text or "").strip()))

        # /feed/ remains accessible to humans with noindex, follow
        feed_page = self.client.get("/feed/")
        self.assertEqual(feed_page.status_code, 200)
        self.assertContains(feed_page, 'content="noindex, follow"')

    def test_home_and_nav_point_to_guides(self):
        home = self.client.get("/")
        self.assertContains(home, "/guides/")
        self.assertContains(home, "Send on WhatsApp")
        self.assertContains(home, "youtube.com/shorts/0YkQVpjcPG4")
        self.assertContains(home, "static/js/share")
        self.assertContains(home, "Tamil Nadu’s Open Job &amp; Career Community.")

    def test_ctc_and_resume_expanded_notes(self):
        ctc = self.client.get(reverse("pages:ctc"))
        self.assertContains(ctc, "Monthly vs annual CTC")
        self.assertContains(ctc, "ESI and tax")
        resume = self.client.get(reverse("pages:resume"))
        self.assertContains(resume, "Walk-in Interviews vs Email Applications")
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


class LayoffNewsAndStoriesTests(TestCase):
    def test_layoff_support_branding_and_all_news_articles_en_ta(self):
        from pages.layoff_news_data import LAYOFF_NEWS

        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertContains(home, "Layoff Support")
        self.assertNotContains(home, "Layoff Help &amp; Tools")
        self.assertContains(home, "/layoff/news/")
        self.assertContains(home, "/layoff/stories/")

        idx = self.client.get(reverse("pages:layoff-news-index"))
        self.assertEqual(idx.status_code, 200)
        self.assertContains(idx, '"@type":"CollectionPage"')
        self.assertGreaterEqual(len(LAYOFF_NEWS), 12)
        for item in LAYOFF_NEWS:
            self.assertContains(idx, item["slug"])
            url = reverse("pages:layoff-news-detail", kwargs={"slug": item["slug"]})
            en = self.client.get(url + "?lang=en")
            self.assertEqual(en.status_code, 200, item["slug"])
            self.assertContains(en, item["title_en"])
            self.assertContains(en, '"@type":"NewsArticle"')
            self.assertContains(en, '"citation":')
            self.assertContains(en, "News Sources &amp; Official References")
            self.assertContains(en, "Practical Checklist for Affected Employees")
            self.assertNotContains(en, "2027")
            self.assertNotContains(en, "F&amp;F")
            ta = self.client.get(url + "?lang=ta")
            self.assertEqual(ta.status_code, 200, item["slug"])
            self.assertContains(ta, item["title_ta"])
            self.assertContains(ta, "செய்தி ஆதாரங்கள்")

        self.assertEqual(self.client.get("/layoff/news/non-existent-slug/").status_code, 404)

        sitemap = self.client.get("/sitemap.xml")
        self.assertContains(sitemap, "/layoff/news/")
        self.assertContains(sitemap, "/layoff/stories/")
        self.assertContains(sitemap, "/layoff/news/tcs-bench-restructuring-employee-guide/")

    def test_layoff_stories_seeded_create_anonymous_comment_react_and_privacy(self):
        from django.contrib.auth.models import User
        from seekers.models import LayoffStory, StoryComment

        # Seeded stories exist from migration 0011
        listing = self.client.get(reverse("stories:list"))
        self.assertEqual(listing.status_code, 200)
        self.assertContains(listing, "Layoff Stories")
        self.assertGreaterEqual(LayoffStory.objects.count(), 3)
        self.assertContains(listing, "OMR IT services project")

        # Anonymous user redirected to login on create
        self.assertEqual(self.client.get(reverse("stories:create")).status_code, 302)

        # Authenticated user creates anonymous story; phone number is blocked
        user = User.objects.create_user("story@example.com", "story@example.com", "S-strong-pass-99", first_name="Deepak")
        self.client.force_login(user)

        blocked = self.client.post(
            reverse("stories:create"),
            {
                "title": "My Chennai layoff experience",
                "sector": "it",
                "district": "chennai",
                "stage": "recent",
                "company_or_sector": "OMR IT firm",
                "body": "I was laid off after 3 years in Chennai. Call me on 9876543210 for details and support.",
                "is_anonymous": True,
            },
        )
        self.assertEqual(blocked.status_code, 200)
        self.assertContains(blocked, "phone number")

        created = self.client.post(
            reverse("stories:create"),
            {
                "title": "How I handled a sudden notice period in Madurai",
                "sector": "bpo",
                "district": "madurai",
                "stage": "bounced_back",
                "company_or_sector": "Madurai Support Centre",
                "body": "When our client process ended suddenly, I verified my PF passbook, asked for written notice pay, and found a new role locally within four weeks.",
                "is_anonymous": True,
            },
        )
        story = LayoffStory.objects.get(title="How I handled a sudden notice period in Madurai")
        self.assertRedirects(created, story.get_absolute_url())

        detail = self.client.get(story.get_absolute_url())
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, "Anonymous Member")
        self.assertNotContains(detail, "Deepak")
        self.assertContains(detail, '"@type":"DiscussionForumPosting"')

        # Another member comments & reacts
        helper = User.objects.create_user("helper@example.com", "helper@example.com", "H-strong-pass-99", first_name="Kavitha")
        self.client.force_login(helper)
        comment_res = self.client.post(
            story.get_absolute_url(),
            {"body": "Thank you for sharing this Madurai comeback story — very helpful!"},
        )
        self.assertEqual(comment_res.status_code, 302)
        c = StoryComment.objects.get(story=story)
        self.assertContains(self.client.get(story.get_absolute_url()), "Kavitha")

        # Nested reply
        reply_res = self.client.post(
            story.get_absolute_url(),
            {"body": "Wishing you the best in the new role.", "parent": c.pk},
        )
        self.assertEqual(reply_res.status_code, 302)
        self.assertEqual(StoryComment.objects.filter(story=story).count(), 2)

        # Toggle supportive reaction
        react_res = self.client.post(
            reverse("stories:react", args=[story.slug]),
            {"emoji": "🤝"},
            HTTP_ACCEPT="application/json",
        )
        self.assertEqual(react_res.status_code, 200)
        self.assertTrue(react_res.json()["reactions"][0]["mine"])
        self.assertEqual(react_res.json()["reactions"][0]["count"], 1)

        # Filtered stories page is noindex
        filtered = self.client.get(reverse("stories:list"), {"stage": "bounced_back"})
        self.assertContains(filtered, "noindex")

        # Author can edit and delete
        self.client.force_login(user)
        edit_res = self.client.get(reverse("stories:edit", args=[story.slug]))
        self.assertEqual(edit_res.status_code, 200)
        del_res = self.client.post(reverse("stories:delete", args=[story.slug]))
        self.assertRedirects(del_res, reverse("stories:list"))
        self.assertFalse(LayoffStory.objects.filter(pk=story.pk).exists())


class GrowthCalculatorsTrackerAndNewsSitemapTests(TestCase):
    def test_pf_calculator_rules_and_bilingual(self):
        url = reverse("pages:layoff-pf-calc")
        for qs in ("", "?lang=ta"):
            r = self.client.get(url + qs)
            self.assertEqual(r.status_code, 200)
            self.assertContains(r, "/static/og/pf-calculator.jpg")
            self.assertContains(r, '"@type":"WebApplication"')

        # 12+ months unemployed, under 5 years, PAN linked -> 10% TDS on 2,00,000 = 20,000 -> net 1,80,000
        res10 = self.client.post(
            url + "?lang=en",
            {
                "pf_balance": "200000",
                "service_years": "3",
                "service_months": "6",
                "unemployed_months": "12",
                "pan_linked": "1",
            },
        )
        self.assertEqual(res10.status_code, 200)
        self.assertContains(res10, "1,80,000")
        self.assertContains(res10, "20,000")

        # Without PAN -> 20% TDS (Finance Act 2023 reduced from 30% to 20%): 40,000 -> net 1,60,000
        res20 = self.client.post(
            url + "?lang=en",
            {
                "pf_balance": "200000",
                "service_years": "3",
                "service_months": "6",
                "unemployed_months": "12",
            },
        )
        self.assertEqual(res20.status_code, 200)
        self.assertContains(res20, "1,60,000")
        self.assertContains(res20, "40,000")

        # 5+ years -> 0% TDS -> full 2,00,000
        res0 = self.client.post(
            url + "?lang=en",
            {
                "pf_balance": "200000",
                "service_years": "5",
                "service_months": "0",
                "unemployed_months": "12",
                "pan_linked": "1",
            },
        )
        self.assertEqual(res0.status_code, 200)
        self.assertContains(res0, "Tax-free withdrawal")

        # 1-11 months unemployed -> 75% Form 31 advance (1,50,000), 25% retained (50,000)
        res31 = self.client.post(
            url + "?lang=en",
            {
                "pf_balance": "200000",
                "service_years": "6",
                "service_months": "0",
                "unemployed_months": "1",
                "pan_linked": "1",
            },
        )
        self.assertEqual(res31.status_code, 200)
        self.assertContains(res31, "1,50,000")
        self.assertContains(res31, "50,000")

    def test_notice_buyout_calculator_and_cbic_rule(self):
        url = reverse("pages:layoff-notice-buyout")
        for qs in ("", "?lang=ta"):
            r = self.client.get(url + qs)
            self.assertEqual(r.status_code, 200)
            self.assertContains(r, "/static/og/notice-buyout.jpg")

        # Gross 90,000, Basic 36,000, 90 days contract, 30 served -> 60 shortfall
        # Basic buyout (30 divisor) = 72,000; Gross buyout = 1,80,000
        res = self.client.post(
            url,
            {
                "gross": "90000",
                "basic": "36000",
                "contract_days": "90",
                "served_days": "30",
                "calc_basis": "basic",
                "divisor": "30",
            },
        )
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "72,000")
        self.assertContains(res, "1,80,000")
        self.assertContains(res, "178/10/2022-GST")

    def test_tracker_district_crosslinks_and_news_sitemap(self):
        import xml.etree.ElementTree as ET

        tracker_en = self.client.get(reverse("pages:layoff-tracker"))
        self.assertEqual(tracker_en.status_code, 200)
        self.assertContains(tracker_en, "/static/og/layoff-tracker.jpg")
        self.assertContains(tracker_en, "Chennai Banking &amp; Insurance GCCs")

        tracker_ta = self.client.get(reverse("pages:layoff-tracker") + "?lang=ta")
        self.assertEqual(tracker_ta.status_code, 200)

        chennai = self.client.get(reverse("pages:district-detail", kwargs={"district": "chennai"}) + "?lang=en")
        self.assertEqual(chennai.status_code, 200)
        self.assertContains(chennai, "Relevant Hiring &amp; Layoff Briefings for Chennai")
        self.assertContains(chennai, "tcs-bench-restructuring-employee-guide")

        # News detail includes 1200x630 OG image and NewsArticle image schema
        art = self.client.get(
            reverse("pages:layoff-news-detail", kwargs={"slug": "tcs-bench-restructuring-employee-guide"})
        )
        self.assertEqual(art.status_code, 200)
        self.assertContains(art, "/static/og/news/tcs-bench-restructuring-employee-guide.jpg")
        self.assertContains(art, '"width":1200')

        # Google News sitemap is valid XML obeying the 48-hour freshness rule and listed in robots.txt
        from datetime import date, timedelta
        from django.utils import timezone
        from pages.layoff_news_data import LAYOFF_NEWS

        ns = self.client.get(reverse("news-sitemap"))
        self.assertEqual(ns.status_code, 200)
        root = ET.fromstring(ns.content)
        urls = list(root)
        cutoff = timezone.localdate() - timedelta(days=2)
        recent_count = sum(1 for item in LAYOFF_NEWS if date.fromisoformat(item["published"]) >= cutoff)
        self.assertEqual(len(urls), recent_count * 2)

        robots = self.client.get(reverse("robots"))
        self.assertContains(robots, "/news-sitemap.xml")

        sitemap = self.client.get(reverse("sitemap"))
        self.assertContains(sitemap, "/layoff/pf-calculator/")
        self.assertContains(sitemap, "/layoff/notice-buyout/")
        self.assertContains(sitemap, "/layoff/tracker/")


class GoogleAuthAndRealisticSeedTests(TestCase):
    def test_realistic_dates_and_comments_migration_applied(self):
        from seekers.models import LayoffStory, StoryComment

        stories = list(LayoffStory.objects.order_by("created_at"))
        self.assertGreaterEqual(len(stories), 3)
        # Seeded stories have distinct calendar dates, not identical timestamps
        distinct_dates = {s.created_at.date() for s in stories}
        self.assertGreaterEqual(len(distinct_dates), 3)
        self.assertGreaterEqual(StoryComment.objects.count(), 6)

    def test_google_signin_creates_user_links_existing_and_blocks_staff(self):
        import json
        from unittest.mock import patch
        from django.contrib.auth.models import User
        from django.test import override_settings

        url = reverse("google-login")
        csrf_res = self.client.get(reverse("google-csrf"))
        self.assertEqual(csrf_res.status_code, 200)
        self.assertIn("csrfToken", csrf_res.json())

        # Disabled when GOOGLE_CLIENT_ID is empty
        with override_settings(GOOGLE_CLIENT_ID=""):
            res = self.client.post(
                url,
                data=json.dumps({"credential": "x.y.z", "next": "/layoff/stories/"}),
                content_type="application/json",
                HTTP_ACCEPT="application/json",
            )
            self.assertEqual(res.status_code, 503)

        # Enabled: renders Continue with Google button & One-Tap hook on login
        with override_settings(GOOGLE_CLIENT_ID="test-client-id.apps.googleusercontent.com"):
            login_page = self.client.get(reverse("login"))
            self.assertContains(login_page, "test-client-id.apps.googleusercontent.com")
            self.assertContains(login_page, "data-google-btn")

            # New Google user sign-in
            with patch(
                "seekers.google_auth.verify_google_id_token",
                return_value={"email": "new.member@gmail.com", "name": "Surya", "sub": "12345"},
            ):
                ok = self.client.post(
                    url,
                    data=json.dumps({"credential": "valid.jwt.token", "next": "/layoff/stories/"}),
                    content_type="application/json",
                    HTTP_ACCEPT="application/json",
                )
                self.assertEqual(ok.status_code, 200)
                self.assertEqual(ok.json()["redirect"], "/layoff/stories/")
                u = User.objects.get(email="new.member@gmail.com")
                self.assertEqual(u.first_name, "Surya")
                self.assertFalse(u.has_usable_password())
                # Google-only user should not be shown the local Password change nav link
                stories_pg = self.client.get(reverse("stories:list"))
                self.assertNotContains(stories_pg, reverse("password_change"))
                self.assertContains(stories_pg, "/static/og/layoff-stories.jpg")

            self.client.logout()

            # Staff account cannot auto-login via Google
            User.objects.create_user("staff@example.com", "staff@example.com", "StrongPass!99", is_staff=True)
            with patch(
                "seekers.google_auth.verify_google_id_token",
                return_value={"email": "staff@example.com", "name": "Admin", "sub": "99999"},
            ):
                blocked = self.client.post(
                    url,
                    data=json.dumps({"credential": "valid.jwt.token", "next": "/"}),
                    content_type="application/json",
                    HTTP_ACCEPT="application/json",
                )
                self.assertEqual(blocked.status_code, 403)

            # External redirect is sanitized to internal default
            with patch(
                "seekers.google_auth.verify_google_id_token",
                return_value={"email": "new.member@gmail.com", "name": "Surya", "sub": "12345"},
            ):
                safe = self.client.post(
                    url,
                    data=json.dumps({"credential": "valid.jwt.token", "next": "https://evil.example/phish"}),
                    content_type="application/json",
                    HTTP_ACCEPT="application/json",
                )
                self.assertEqual(safe.status_code, 200)
                self.assertEqual(safe.json()["redirect"], reverse("seekers:list"))

            # Auth pages never loop back to /accounts/login/ or /accounts/register/
            self.client.logout()
            login_page_no_next = self.client.get(reverse("login"))
            self.assertContains(login_page_no_next, 'data-next=""')
            self.assertEqual(
                login_page_no_next.headers.get("Cross-Origin-Opener-Policy"),
                "same-origin-allow-popups",
            )
            with patch(
                "seekers.google_auth.verify_google_id_token",
                return_value={"email": "new.member@gmail.com", "name": "Surya", "sub": "12345"},
            ):
                no_loop = self.client.post(
                    url + "?lang=ta",
                    data=json.dumps({"credential": "valid.jwt.token", "next": "/accounts/login/"}),
                    content_type="application/json",
                    HTTP_ACCEPT="application/json",
                )
                self.assertEqual(no_loop.status_code, 200)
                self.assertEqual(no_loop.json()["redirect"], reverse("seekers:list") + "?lang=ta")

    def test_google_signin_enforces_real_csrf_and_handles_race_condition(self):
        import json
        from unittest.mock import patch
        from django.contrib.auth.models import User
        from django.db import IntegrityError
        from django.test import Client, override_settings

        url = reverse("google-login")
        csrf_url = reverse("google-csrf")
        csrf_client = Client(enforce_csrf_checks=True)

        with override_settings(GOOGLE_CLIENT_ID="test-client-id.apps.googleusercontent.com"):
            # Missing CSRF token must be rejected with 403
            rejected = csrf_client.post(
                url,
                data=json.dumps({"credential": "valid.jwt.token", "next": "/"}),
                content_type="application/json",
                HTTP_ACCEPT="application/json",
            )
            self.assertEqual(rejected.status_code, 403)

            # Fetching CSRF endpoint sets no-store + cookie + JSON token
            csrf_res = csrf_client.get(csrf_url)
            self.assertEqual(csrf_res.status_code, 200)
            self.assertIn("no-store", csrf_res.headers.get("Cache-Control", ""))
            token = csrf_res.json()["csrfToken"]

            with patch(
                "seekers.google_auth.verify_google_id_token",
                return_value={"email": "csrf.member@gmail.com", "name": "Karthik", "sub": "77777"},
            ):
                ok = csrf_client.post(
                    url,
                    data=json.dumps({"credential": "valid.jwt.token", "next": "/layoff/"}),
                    content_type="application/json",
                    HTTP_ACCEPT="application/json",
                    HTTP_X_CSRFTOKEN=token,
                )
                self.assertEqual(ok.status_code, 200)
                self.assertIn("no-store", ok.headers.get("Cache-Control", ""))
                self.assertEqual(ok.json()["redirect"], "/layoff/")
                self.assertTrue(User.objects.filter(email="csrf.member@gmail.com").exists())

            # Race condition: concurrent creation hits IntegrityError -> cleanly fetches existing user
            existing = User.objects.create_user("race.user@gmail.com", "race.user@gmail.com", None)
            existing.set_unusable_password()
            existing.save()
            from seekers.google_auth import _get_or_create_google_user

            orig_filter = User.objects.filter
            call_count = {"n": 0}

            def _racy_filter(*args, **kwargs):
                call_count["n"] += 1
                if call_count["n"] <= 3:
                    return User.objects.none()
                return orig_filter(*args, **kwargs)

            with patch.object(User.objects, "filter", side_effect=_racy_filter):
                user_obj, created = _get_or_create_google_user(
                    {"email": "race.user@gmail.com", "name": "Divya", "sub": "88888"}
                )
            self.assertFalse(created)
            self.assertEqual(user_obj.pk, existing.pk)

    def test_thread_version_microcache_invalidates_on_comment(self):
        from django.contrib.auth.models import User
        from seekers.models import Comment, JobRequest

        post = JobRequest.objects.first()
        self.assertIsNotNone(post)
        thread_url = reverse("seekers:thread", kwargs={"slug": post.slug})
        first = self.client.get(thread_url)
        self.assertEqual(first.status_code, 200)
        etag1 = first.headers["ETag"]

        # Unchanged poll hits cache and returns 304
        cached_poll = self.client.get(thread_url, HTTP_IF_NONE_MATCH=etag1)
        self.assertEqual(cached_poll.status_code, 304)

        # Adding a comment immediately invalidates the thread version cache
        user = User.objects.create_user("polluser@example.com", "polluser@example.com", "StrongPass!99")
        Comment.objects.create(job_request=post, author=user, body="Still hiring in Chennai?")
        after_write = self.client.get(thread_url, HTTP_IF_NONE_MATCH=etag1)
        self.assertEqual(after_write.status_code, 200)
        self.assertNotEqual(after_write.headers["ETag"], etag1)


class KeepaliveAndDbOutageTests(TestCase):
    def setUp(self):
        from django.core.cache import cache

        cache.clear()

    def tearDown(self):
        from django.core.cache import cache

        cache.clear()

    def test_ping_is_zero_db_no_store_noindex_and_disallowed_in_robots(self):
        with self.assertNumQueries(0):
            res = self.client.get(reverse("ping"))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.content, b"ok")
        self.assertIn("no-store", res.headers.get("Cache-Control", ""))
        self.assertIn("noindex", res.headers.get("X-Robots-Tag", ""))

        robots = self.client.get(reverse("robots"))
        self.assertEqual(robots.status_code, 200)
        self.assertContains(robots, "Disallow: /ping/")

    def test_home_falls_back_gracefully_on_database_error(self):
        from unittest.mock import patch
        from django.db import DatabaseError
        from seekers.models import JobRequest, LayoffStory

        with (
            patch.object(JobRequest.objects, "select_related", side_effect=DatabaseError("quota exceeded")),
            patch.object(LayoffStory.objects, "select_related", side_effect=DatabaseError("quota exceeded")),
        ):
            res = self.client.get(reverse("home"))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.context["posts"], [])
        self.assertEqual(res.context["latest_stories"], [])
        self.assertTrue(res.context["latest_news"])

    def test_district_index_does_not_cache_empty_counts_on_database_error(self):
        from unittest.mock import patch
        from django.core.cache import cache
        from django.db import DatabaseError
        from seekers.models import JobRequest

        cache.delete("vp:district_counts")
        with patch.object(JobRequest.objects, "values_list", side_effect=DatabaseError("quota exceeded")):
            res = self.client.get(reverse("pages:district-index"))
        self.assertEqual(res.status_code, 200)
        self.assertIsNone(cache.get("vp:district_counts"))

    def test_configure_postgres_pooler_handles_supabase_neon_and_local(self):
        from config.settings import _configure_postgres_pooler

        supa = {"HOST": "aws-0-us-west-2.pooler.supabase.com", "PORT": "6543"}
        _configure_postgres_pooler(supa)
        self.assertEqual(supa["CONN_MAX_AGE"], 0)
        self.assertTrue(supa["CONN_HEALTH_CHECKS"])
        self.assertTrue(supa["DISABLE_SERVER_SIDE_CURSORS"])
        self.assertEqual(supa["OPTIONS"]["connect_timeout"], 10)
        self.assertEqual(supa["OPTIONS"]["sslmode"], "require")

        neon = {"HOST": "ep-foo-pooler.ap-southeast-1.aws.neon.tech", "PORT": "5432"}
        _configure_postgres_pooler(neon)
        self.assertEqual(neon["CONN_MAX_AGE"], 0)
        self.assertTrue(neon["DISABLE_SERVER_SIDE_CURSORS"])
        self.assertEqual(neon["OPTIONS"]["sslmode"], "require")

        local = {"HOST": "localhost", "PORT": "5432"}
        _configure_postgres_pooler(local)
        self.assertEqual(local["CONN_MAX_AGE"], 60)
        self.assertFalse(local.get("DISABLE_SERVER_SIDE_CURSORS", False))
        self.assertNotIn("sslmode", local["OPTIONS"])


