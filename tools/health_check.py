"""Read-only live health check for velaipechu.com, sitemaps, and article source URLs."""

from __future__ import annotations

import ssl
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pages.layoff_news_data import LAYOFF_NEWS  # noqa: E402

SITE_ENDPOINTS = (
    "https://velaipechu.com/",
    "https://velaipechu.com/sitemap.xml",
    "https://velaipechu.com/news-sitemap.xml",
    "https://velaipechu.com/health/",
)


def main() -> int:
    issues = 0
    print("=== LIVE SITE HEALTH ===")
    for url in SITE_ENDPOINTS:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "VelaiPechuHealthCheck/1.0"},
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                body = resp.read()
                extra = ""
                if url.endswith(".xml"):
                    root = ET.fromstring(body)
                    extra = f" | urls={len(list(root))}"
                print(f"  OK  {resp.status} | {len(body):6d} B{extra} | {url}")
        except Exception as exc:  # noqa: BLE001
            issues += 1
            print(f"  ERR {type(exc).__name__}: {exc} | {url}")

    print("\n=== ARTICLE SOURCE URL CHECK ===")
    # NIC/Indian govt portals sometimes lack system root chains in Python stdlib; allow TLS handshake check.
    relaxed_ctx = ssl._create_unverified_context()
    urls = sorted({s["url"] for item in LAYOFF_NEWS for s in item.get("sources", ())})
    for url in urls:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0"},
        )
        try:
            with urllib.request.urlopen(req, timeout=12, context=relaxed_ctx) as resp:
                print(f"  OK  {resp.status} | {url}")
        except urllib.error.HTTPError as exc:
            issues += 1
            print(f"  ERR {exc.code} | {url}")
        except Exception as exc:  # noqa: BLE001
            print(f"  WARN {type(exc).__name__}: {exc} | {url}")

    print(f"\nSUMMARY: checked {len(SITE_ENDPOINTS)} site endpoints + {len(urls)} unique sources | hard issues={issues}")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
