"""Accessibility, semantic HTML, heading hierarchy, ARIA, and CSS contrast tests."""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase

from pages.layoff_data import LAYOFF_GUIDES
from seekers.models import Comment, JobRequest, LayoffStory

User = get_user_model()


class _A11yHTMLInspector(HTMLParser):
    """Lightweight stdlib HTML parser for semantic & ARIA assertions."""

    def __init__(self) -> None:
        super().__init__()
        self.html_lang: str | None = None
        self.headings: list[int] = []
        self.has_header = False
        self.has_main_id = False
        self.has_footer = False
        self.has_skip_link = False
        self.label_fors: set[str] = set()
        self.inputs: list[dict[str, str]] = []
        self.ids: list[str] = []
        self._label_depth = 0
        self._hidden_stack: list[str] = []

    _VOID_TAGS = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"})

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k: (v or "") for k, v in attrs}
        if "id" in attr_map and attr_map["id"]:
            self.ids.append(attr_map["id"])

        is_hidden = "hidden" in attr_map or attr_map.get("aria-hidden") == "true"
        if is_hidden and tag not in self._VOID_TAGS:
            self._hidden_stack.append(tag)
        in_hidden = bool(self._hidden_stack) or is_hidden

        if tag == "html":
            self.html_lang = attr_map.get("lang")
        elif tag == "header":
            self.has_header = True
        elif tag == "main" and attr_map.get("id") == "main":
            self.has_main_id = True
        elif tag == "footer":
            self.has_footer = True
        elif tag == "a" and attr_map.get("href") == "#main" and "skip" in attr_map.get("class", "").split():
            self.has_skip_link = True
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6") and not in_hidden:
            self.headings.append(int(tag[1]))
        elif tag == "label":
            self._label_depth += 1
            if attr_map.get("for"):
                self.label_fors.add(attr_map["for"])
        elif tag in ("input", "select", "textarea"):
            if attr_map.get("type") != "hidden" and not in_hidden:
                self.inputs.append(
                    {
                        "tag": tag,
                        "id": attr_map.get("id", ""),
                        "name": attr_map.get("name", ""),
                        "aria_label": attr_map.get("aria-label", ""),
                        "aria_labelledby": attr_map.get("aria-labelledby", ""),
                        "in_label": "1" if self._label_depth > 0 else "",
                    }
                )

    def handle_endtag(self, tag: str) -> None:
        if tag == "label" and self._label_depth > 0:
            self._label_depth -= 1
        if self._hidden_stack and self._hidden_stack[-1] == tag:
            self._hidden_stack.pop()


def _inspect_html(html_text: str) -> _A11yHTMLInspector:
    parser = _A11yHTMLInspector()
    parser.feed(html_text)
    return parser


class AccessibilityTemplateTests(TestCase):
    PUBLIC_ROUTES = (
        "/",
        "/requests/",
        "/districts/",
        "/districts/chennai/",
        "/layoff/",
        "/layoff/news/",
        "/layoff/news/tcs-bench-restructuring-employee-guide/",
        "/layoff/tracker/",
        "/layoff/stories/",
        "/layoff/settlement/",
        "/layoff/pf-calculator/",
        "/layoff/notice-buyout/",
        "/layoff/scam-check/",
        "/layoff/decoder/",
        "/tools/ctc/",
        "/tools/resume/",
        "/guides/",
        "/guides/job-scams/",
        "/about/",
        "/disclaimer/",
        "/privacy/",
        "/feed/",
        "/accounts/login/",
        "/accounts/register/",
    )

    def setUp(self) -> None:
        cache.clear()
        self.user = User.objects.create_user(
            username="a11y_tester",
            email="a11y@example.com",
            password="SafePassword123!",
            first_name="Anitha",
        )
        self.post = JobRequest.objects.create(
            author=self.user,
            title="Python Developer in Chennai",
            district="chennai",
            category="it",
            situation="immediate",
            description="Looking for backend Python Django developer openings in Chennai OMR.",
        )
        self.comment = Comment.objects.create(
            job_request=self.post,
            author=self.user,
            body="Check official career portals for Chennai GCC openings.",
        )
        self.story = LayoffStory.objects.create(
            author=self.user,
            title="Navigating bench notice period in Chennai",
            stage="notice",
            sector="it",
            district="chennai",
            company_or_sector="IT Services",
            body="Sharing how I checked my settlement and updated my resume calmly.",
        )

    def tearDown(self) -> None:
        cache.clear()

    def _assert_page_a11y(self, path: str, lang: str) -> None:
        sep = "&" if "?" in path else "?"
        resp = self.client.get(f"{path}{sep}lang={lang}")
        self.assertEqual(resp.status_code, 200, f"Expected 200 on {path} ({lang})")
        html_text = resp.content.decode("utf-8")
        info = _inspect_html(html_text)

        self.assertEqual(info.html_lang, lang, f"Wrong <html lang> on {path}")
        self.assertTrue(info.has_header, f"Missing <header> on {path} ({lang})")
        self.assertTrue(info.has_main_id, f"Missing <main id='main'> on {path} ({lang})")
        self.assertTrue(info.has_footer, f"Missing <footer> on {path} ({lang})")
        self.assertTrue(info.has_skip_link, f"Missing skip-to-content link on {path} ({lang})")

        h1_count = sum(1 for lvl in info.headings if lvl == 1)
        self.assertEqual(h1_count, 1, f"Expected exactly 1 <h1> on {path} ({lang}), found {h1_count}")
        for prev, curr in zip(info.headings, info.headings[1:]):
            self.assertLessEqual(
                curr,
                prev + 1,
                f"Heading level skip h{prev}->h{curr} on {path} ({lang}): {info.headings}",
            )

        for field in info.inputs:
            has_label = bool(
                field["in_label"]
                or field["aria_label"]
                or field["aria_labelledby"]
                or (field["id"] and field["id"] in info.label_fors)
            )
            self.assertTrue(has_label, f"Unlabeled form control {field} on {path} ({lang})")

        # Language switcher must have descriptive aria-label
        self.assertIn('aria-label="English (current)"' if lang == "en" else 'aria-label="Switch to English"', html_text)

    def test_public_routes_landmarks_headings_and_labels_bilingual(self) -> None:
        routes = list(self.PUBLIC_ROUTES) + [
            self.post.get_absolute_url(),
            self.story.get_absolute_url(),
        ]
        for lang in ("en", "ta"):
            for route in routes:
                with self.subTest(route=route, lang=lang):
                    self._assert_page_a11y(route, lang)

    def test_calculator_live_regions_and_post_results(self) -> None:
        # CTC (GET)
        for lang in ("en", "ta"):
            r = self.client.get(f"/tools/ctc/?ctc=900000&lang={lang}")
            self.assertEqual(r.status_code, 200)
            html = r.content.decode("utf-8")
            self.assertIn('id="result" tabindex="-1" aria-live="polite"', html)
            self.assertIn('aria-describedby="ctc-split-help"', html)

        # Settlement (POST result + live savings slider region + localized bar aria-label)
        for lang, expected_bar_label in (
            ("en", 'aria-label="Settlement breakup"'),
            ("ta", 'aria-label="இறுதி செட்டில்மென்ட் பகிர்வு"'),
        ):
            r = self.client.post(
                f"/layoff/settlement/?lang={lang}",
                {
                    "gross": "60000",
                    "years": "5",
                    "notice": "60",
                    "leave": "15",
                    "expenses": "30000",
                    "savings": "120000",
                },
            )
            self.assertEqual(r.status_code, 200)
            html = r.content.decode("utf-8")
            self.assertIn('id="result" tabindex="-1" aria-live="polite"', html)
            self.assertIn(expected_bar_label, html)
            self.assertIn('class="lo-runway-top" aria-live="polite" aria-atomic="true"', html)
            self.assertIn('aria-describedby="trim-slider-help"', html)

        # Settlement invalid input -> role="alert"
        r_err = self.client.post("/layoff/settlement/", {"gross": "abc"})
        self.assertEqual(r_err.status_code, 200)
        self.assertIn('role="alert"', r_err.content.decode("utf-8"))

        # PF calculator live region + aria-describedby
        r_pf = self.client.post(
            "/layoff/pf-calculator/",
            {"pf_balance": "350000", "service_years": "3", "service_months": "6", "unemployed_months": "1", "pan_linked": "1"},
        )
        self.assertEqual(r_pf.status_code, 200)
        pf_html = r_pf.content.decode("utf-8")
        self.assertIn('id="result" tabindex="-1" aria-live="polite"', pf_html)
        self.assertIn('aria-describedby="pf-balance-help"', pf_html)
        self.assertIn('aria-describedby="pf-service-help"', pf_html)

        # Notice buyout live region + zero heading skips
        r_nb = self.client.post(
            "/layoff/notice-buyout/",
            {"gross": "75000", "contract_days": "90", "served_days": "30", "calc_basis": "basic", "divisor": "30"},
        )
        self.assertEqual(r_nb.status_code, 200)
        nb_html = r_nb.content.decode("utf-8")
        self.assertIn('id="result" tabindex="-1" aria-live="polite"', nb_html)
        nb_info = _inspect_html(nb_html)
        for prev, curr in zip(nb_info.headings, nb_info.headings[1:]):
            self.assertLessEqual(curr, prev + 1)

        # Scam check live region
        r_sc = self.client.post("/layoff/scam-check/", {"message": "Pay Rs 999 registration fee via UPI today"})
        self.assertEqual(r_sc.status_code, 200)
        self.assertIn('id="result" tabindex="-1" aria-live="polite"', r_sc.content.decode("utf-8"))

    def test_filter_pills_and_reaction_buttons_aria(self) -> None:
        for path in ("/layoff/decoder/", "/layoff/news/", "/layoff/tracker/"):
            html = self.client.get(path).content.decode("utf-8")
            self.assertIn('aria-pressed="true"', html, f"Missing active aria-pressed on {path}")
            self.assertIn('role="status" aria-live="polite" data-decoder-empty', html, f"Missing live empty status on {path}")

        story_html = self.client.get(self.story.get_absolute_url()).content.decode("utf-8")
        self.assertIn('class="story-react-btn" aria-pressed="false"', story_html)

        req_html = self.client.get(self.post.get_absolute_url()).content.decode("utf-8")
        self.assertIn('aria-pressed="false" aria-label="React ', req_html)

    def test_css_contrast_fix_and_balanced_braces(self) -> None:
        css_dir = Path(settings.BASE_DIR) / "static" / "css"
        tokens = (css_dir / "tokens.css").read_text(encoding="utf-8")
        layoff = (css_dir / "layoff.css").read_text(encoding="utf-8")

        self.assertEqual(tokens.count("{"), tokens.count("}"), "Unbalanced braces in tokens.css")
        self.assertEqual(layoff.count("{"), layoff.count("}"), "Unbalanced braces in layoff.css")
        self.assertIn(
            ".info-card a:not(.btn-primary):not(.btn-external):not(.link-pill):not(.district-pill):not(.section-link)",
            tokens,
        )
        self.assertIn(".skip:focus-visible", tokens)
        self.assertIn("min-width: 44px;", tokens)
        self.assertIn("min-height: 44px;", tokens)
        self.assertIn(".btn-hero-primary:focus-visible", tokens)
        self.assertIn('.control[aria-invalid="true"]', tokens)
        self.assertIn("@media print", tokens)
        self.assertIn("@media (forced-colors: active)", tokens)
        self.assertIn("Plus Jakarta Sans Fallback", tokens)
        self.assertIn("Anek Tamil Fallback", tokens)
        self.assertIn("min-height: 100px;", tokens)
        self.assertIn("min-height: 44px;", layoff)
        self.assertIn("min-width: 44px;", layoff)
        self.assertIn("print-color-adjust: exact;", layoff)
        self.assertIn("@media (forced-colors: active)", layoff)
        self.assertIn("position: relative;", layoff)

    def test_skip_link_main_tabindex_external_hints_and_district_meta(self) -> None:
        for lang, hint in (("en", "opens in new tab"), ("ta", "புதிய தாவலில் திறக்கும்")):
            home_html = self.client.get(f"/?lang={lang}").content.decode("utf-8")
            self.assertIn('<main id="main" tabindex="-1">', home_html)
            if lang == "en":
                self.assertNotIn("anek-tamil-tamil", home_html)
            else:
                self.assertIn("anek-tamil-tamil", home_html)

            news_html = self.client.get(
                f"/layoff/news/tcs-bench-restructuring-employee-guide/?lang={lang}"
            ).content.decode("utf-8")
            self.assertIn(hint, news_html)

            priv_html = self.client.get(f"/privacy/?lang={lang}").content.decode("utf-8")
            self.assertIn(hint, priv_html)

            dist_html = self.client.get(f"/districts/chennai/?lang={lang}").content.decode("utf-8")
            import html as html_lib
            import re
            m = re.search(r'<meta name="description" content="([^"]+)"', dist_html)
            self.assertIsNotNone(m)
            self.assertLessEqual(len(html_lib.unescape(m.group(1))), 160, f"District meta desc too long ({lang}): {m.group(1)}")

    def test_resume_structured_data_breadcrumbs_and_news_meta_desc(self) -> None:
        import html as html_lib
        import re

        for lang in ("en", "ta"):
            res_html = self.client.get(f"/tools/resume/?lang={lang}").content.decode("utf-8")
            self.assertIn('"@type":"BreadcrumbList"', res_html)
            self.assertIn('"@type":"Article"', res_html)
            self.assertIn('class="crumbs"', res_html)

            news_html = self.client.get(
                f"/layoff/news/tcs-bench-restructuring-employee-guide/?lang={lang}"
            ).content.decode("utf-8")
            m = re.search(r'<meta name="description" content="([^"]+)"', news_html)
            self.assertIsNotNone(m)
            self.assertLessEqual(
                len(html_lib.unescape(m.group(1))),
                160,
                f"News meta desc too long ({lang}): {m.group(1)}",
            )

    def test_calculator_invalid_inputs_set_aria_invalid_and_describedby(self) -> None:
        r_ctc = self.client.get("/tools/ctc/?ctc=notanumber")
        self.assertEqual(r_ctc.status_code, 200)
        ctc_html = r_ctc.content.decode("utf-8")
        self.assertIn('aria-invalid="true" aria-describedby="ctc-error"', ctc_html)
        self.assertIn('id="ctc-error" role="alert"', ctc_html)

        r_set = self.client.post("/layoff/settlement/", {"gross": "abc"})
        self.assertEqual(r_set.status_code, 200)
        set_html = r_set.content.decode("utf-8")
        self.assertIn('aria-invalid="true" aria-describedby="settlement-error"', set_html)
        self.assertIn('id="settlement-error" role="alert"', set_html)

        r_pf = self.client.post("/layoff/pf-calculator/", {"pf_balance": "abc"})
        self.assertEqual(r_pf.status_code, 200)
        pf_html = r_pf.content.decode("utf-8")
        self.assertIn('aria-invalid="true" aria-describedby="pf-balance-help pf-error"', pf_html)
        self.assertIn('id="pf-error" role="alert"', pf_html)

        r_nb = self.client.post("/layoff/notice-buyout/", {"gross": "abc", "contract_days": "90", "served_days": "30"})
        self.assertEqual(r_nb.status_code, 200)
        nb_html = r_nb.content.decode("utf-8")
        self.assertIn('aria-invalid="true" aria-describedby="buyout-error"', nb_html)
        self.assertIn('id="buyout-error" role="alert"', nb_html)

    def test_empty_filter_recovery_and_form_error_alerts_bilingual(self) -> None:
        for lang, clear_text in (("en", "Clear filters"), ("ta", "வடிகட்டிகளை அழி")):
            r_req = self.client.get(f"/requests/?q=zzznomatch999&lang={lang}")
            self.assertEqual(r_req.status_code, 200)
            self.assertIn(clear_text, r_req.content.decode("utf-8"))

            r_story = self.client.get(f"/layoff/stories/?q=zzznomatch999&lang={lang}")
            self.assertEqual(r_story.status_code, 200)
            self.assertIn(clear_text, r_story.content.decode("utf-8"))

            r_about = self.client.post(f"/about/?lang={lang}", {"name": "", "email": "bad", "body": ""})
            self.assertEqual(r_about.status_code, 200)
            about_html = r_about.content.decode("utf-8")
            self.assertIn('class="errorlist" role="alert"', about_html)
            self.assertIn('class="field-has-error"', about_html)

    def test_ad_slot_template_localizes_aria_label(self) -> None:
        ad_tpl = (Path(settings.BASE_DIR) / "templates" / "partials" / "ad_slot.html").read_text(encoding="utf-8")
        self.assertIn('aria-label="{% if ui_lang == \'ta\' %}விளம்பரம்{% else %}Advertisement{% endif %}"', ad_tpl)

    def test_layoff_guide_detail_og_type_article(self) -> None:
        slug = LAYOFF_GUIDES[0]["slug"]
        for lang in ("en", "ta"):
            resp = self.client.get(f"/layoff/guides/{slug}/?lang={lang}")
            self.assertEqual(resp.status_code, 200)
            self.assertIn('<meta property="og:type" content="article">', resp.content.decode("utf-8"))

    def test_auth_links_do_not_reflect_untrusted_next_url(self) -> None:
        for path in ("/accounts/login/", "/accounts/register/"):
            resp = self.client.get(f"{path}?next=https://evil.example/phish")
            self.assertEqual(resp.status_code, 200)
            html = resp.content.decode("utf-8")
            self.assertNotIn("evil.example", html)
        resp_ok = self.client.get("/accounts/login/?next=/requests/new/")
        self.assertIn('href="/accounts/register/?next=/requests/new/"', resp_ok.content.decode("utf-8"))
