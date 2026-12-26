"""Full VelaiPechu HTML, SEO, JSON-LD, Sitemap, News Sitemap, RSS & CSS audit."""

from __future__ import annotations

import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402
from listings.choices import District  # noqa: E402
from pages.guides import GUIDES  # noqa: E402
from pages.layoff_data import LAYOFF_GUIDES  # noqa: E402
from pages.layoff_news_data import LAYOFF_NEWS  # noqa: E402


def main() -> int:
    client = Client(HTTP_HOST="velaipechu.com")
    issues: list[str] = []

    routes = [
        "/",
        "/requests/",
        "/districts/",
        "/layoff/",
        "/layoff/news/",
        "/layoff/tracker/",
        "/layoff/stories/",
        "/layoff/settlement/",
        "/layoff/pf-calculator/",
        "/layoff/notice-buyout/",
        "/layoff/scam-check/",
        "/layoff/decoder/",
        "/guides/",
        "/tools/ctc/",
        "/tools/resume/",
        "/about/",
        "/disclaimer/",
        "/privacy/",
        "/feed/",
    ]
    for slug, _ in District.choices:
        routes.append(f"/districts/{slug}/")
    for g in GUIDES:
        routes.append(f"/guides/{g['slug']}/")
    for g in LAYOFF_GUIDES:
        routes.append(f"/layoff/guides/{g['slug']}/")
    for item in LAYOFF_NEWS:
        routes.append(f"/layoff/news/{item['slug']}/")

    ld_re = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.DOTALL)
    title_re = re.compile(r"<title>(.*?)</title>", re.DOTALL)
    og_desc_re = re.compile(r'<meta property="og:description" content="(.*?)"', re.DOTALL)
    meta_desc_re = re.compile(r'<meta name="description" content="(.*?)"', re.DOTALL)
    canon_re = re.compile(r'<link rel="canonical" href="(.*?)"')

    for lang in ("en", "ta"):
        for path in routes:
            url = f"{path}?lang={lang}"
            res = client.get(url)
            if res.status_code != 200:
                issues.append(f"HTTP {res.status_code} on {url}")
                continue
            html = res.content.decode("utf-8")
            if "{{" in html or "{%" in html:
                issues.append(f"Unrendered template tag on {url}")
            if not title_re.search(html):
                issues.append(f"Missing <title> on {url}")
            if not canon_re.search(html):
                issues.append(f"Missing canonical on {url}")
            for m in ld_re.findall(html):
                try:
                    json.loads(m)
                except Exception as exc:  # noqa: BLE001
                    issues.append(f"Invalid JSON-LD on {url}: {exc}")
            if path != "/" and lang == "en":
                og = og_desc_re.search(html)
                md = meta_desc_re.search(html)
                if og and og.group(1).startswith("Looking for a job in Tamil Nadu? Post what you need"):
                    issues.append(f"Generic fallback og:description on {url}")
                if md and len(md.group(1)) < 40:
                    issues.append(f"Short meta description ({len(md.group(1))} chars) on {url}")
            if lang == "en" and any(w in html for w in ("2027", "F&amp;F", "Survival Sheet", "Layoff Hub")):
                issues.append(f"Banned jargon on {url}")

    for xml_path in ("/sitemap.xml", "/news-sitemap.xml", "/feed.xml"):
        r = client.get(xml_path)
        if r.status_code != 200:
            issues.append(f"HTTP {r.status_code} on {xml_path}")
        else:
            try:
                root = ET.fromstring(r.content)
                if xml_path in ("/sitemap.xml", "/news-sitemap.xml"):
                    print(f"{xml_path} valid XML with {len(list(root))} <url> entries")
                else:
                    print(f"{xml_path} valid XML")
            except Exception as exc:  # noqa: BLE001
                issues.append(f"Invalid XML on {xml_path}: {exc}")

    for css_path in (ROOT / "static" / "css" / "tokens.css", ROOT / "static" / "css" / "layoff.css"):
        txt = css_path.read_text(encoding="utf-8")
        if txt.count("{") != txt.count("}"):
            issues.append(f"CSS brace mismatch in {css_path.name}: {{={txt.count('{')} }}={txt.count('}')}")

    print(f"Checked {len(routes) * 2} HTML pages + sitemaps + feed + CSS")
    print(f"Issues found: {len(issues)}")
    for item in issues[:40]:
        print(" -", item)
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
