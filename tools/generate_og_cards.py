"""Generate crisp 1200x630 JPEG Open Graph & Google Discover cards using local Chrome CDP."""

from __future__ import annotations

import base64
import html
import io
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pages.layoff_news_data import LAYOFF_NEWS, format_news_date  # noqa: E402

STATIC_DIR = ROOT / "static"
OG_DIR = STATIC_DIR / "og"
OG_NEWS_DIR = OG_DIR / "news"
OG_NEWS_DIR.mkdir(parents=True, exist_ok=True)


def vp_emblem_svg(size: int = 46, *, full_bleed: bool = False, uid: str = "og") -> str:
    """Master Monolith VP Nexus SVG (squircle for UI/OG, full-bleed for circular/iOS masks)."""
    rx = 0 if full_bleed else 16
    border = (
        ""
        if full_bleed
        else f'<rect x="1" y="1" width="62" height="62" rx="{rx - 1}" fill="none" stroke="rgba(110,231,183,0.34)" stroke-width="1.35"/>'
    )
    # Full-bleed icons (YouTube/WhatsApp/Google circular crops) scale the mark gently into the safe inner 76% circle.
    transform = ' transform="translate(32 32) scale(0.86) translate(-32 -32)"' if full_bleed else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="{size}" height="{size}">
  <defs>
    <linearGradient id="vpbg-{uid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#112a26"/>
      <stop offset="55%" stop-color="#0a1816"/>
      <stop offset="100%" stop-color="#050b0a"/>
    </linearGradient>
    <radialGradient id="vpgw-{uid}" cx="78%" cy="25%" r="60%">
      <stop offset="0%" stop-color="#34d399" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="#34d399" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="vpv-{uid}" x1="0" y1="0" x2="0.8" y2="1">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="100%" stop-color="#e2e8f0"/>
    </linearGradient>
    <linearGradient id="vpp-{uid}" x1="0" y1="1" x2="1" y2="0">
      <stop offset="0%" stop-color="#0f766e"/>
      <stop offset="52%" stop-color="#10b981"/>
      <stop offset="100%" stop-color="#6ee7b7"/>
    </linearGradient>
  </defs>
  <rect width="64" height="64" rx="{rx}" fill="url(#vpbg-{uid})"/>
  <rect width="64" height="64" rx="{rx}" fill="url(#vpgw-{uid})"/>
  {border}
  <g{transform}>
    <polygon points="10.2,17.5 17.8,17.5 23.8,37.8 30.4,17.5 37.8,17.5 27.8,47.5 19.8,47.5" fill="url(#vpv-{uid})"/>
    <path fill-rule="evenodd" d="M40.6 17.5 H47.6 C52.7 17.5 55.8 20.8 55.8 25.8 C55.8 31 52.5 34.4 47.2 34.4 H40.5 L36.1 47.5 H29.5 L39.5 17.5 Z M43.9 23.1 L42.0 28.9 H46.5 C48.4 28.9 49.6 27.7 49.6 25.9 C49.6 24.2 48.5 23.1 46.6 23.1 Z" fill="url(#vpp-{uid})"/>
  </g>
</svg>"""


def build_logo_html(size: int) -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>*{{margin:0;padding:0}}html,body{{width:{size}px;height:{size}px;overflow:hidden;background:#071311}}svg{{display:block;width:{size}px;height:{size}px}}</style></head><body>{vp_emblem_svg(size, full_bleed=True, uid='ico')}</body></html>"""


def build_og_cover_html() -> str:
    return f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
  @font-face {{ font-family: 'PJS'; src: url('{FONT_LATIN}') format('woff2'); font-weight: 400 800; }}
  @font-face {{ font-family: 'AT'; src: url('{FONT_TAMIL}') format('woff2'); font-weight: 400 800; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1280px; height: 720px; overflow: hidden;
    font-family: 'PJS', 'AT', system-ui, sans-serif;
    background: radial-gradient(circle at 82% 20%, rgba(16, 185, 129, 0.28), transparent 46%),
                radial-gradient(circle at 14% 88%, rgba(15, 118, 110, 0.24), transparent 48%),
                linear-gradient(135deg, #06100e 0%, #0b1c19 55%, #071311 100%);
    color: #f8fafc;
  }}
  .frame {{
    position: relative; width: 1280px; height: 720px; padding: 64px 76px 56px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .accent-bar {{
    position: absolute; top: 0; left: 0; right: 0; height: 8px;
    background: linear-gradient(90deg, #10b981 0%, #34d399 48%, #0f766e 100%);
  }}
  .top-row {{ display: flex; align-items: center; justify-content: space-between; }}
  .pill {{
    padding: 10px 22px; border-radius: 999px; font-size: 17px; font-weight: 800;
    letter-spacing: 0.08em; text-transform: uppercase; color: #6ee7b7;
    background: rgba(16, 185, 129, 0.14); border: 1.5px solid rgba(52, 211, 153, 0.42);
  }}
  .domain {{ font-size: 22px; font-weight: 800; color: #34d399; letter-spacing: 0.01em; }}
  .hero {{ display: flex; align-items: center; gap: 44px; }}
  .emblem-wrap {{
    flex: none; border-radius: 36px;
    box-shadow: 0 28px 60px -20px rgba(0, 0, 0, 0.72), 0 0 0 1px rgba(110, 231, 183, 0.2);
  }}
  .emblem-wrap svg {{ display: block; }}
  .copy {{ display: flex; flex-direction: column; gap: 16px; }}
  .wordmark {{ font-size: 74px; font-weight: 800; letter-spacing: -0.03em; line-height: 1.05; }}
  .wordmark .ta {{ font-family: 'AT', sans-serif; color: #ffffff; }}
  .wordmark .en {{ color: #34d399; }}
  .tagline {{ font-size: 29px; font-weight: 700; color: #e2e8f0; line-height: 1.32; max-width: 780px; }}
  .ta-sub {{ font-family: 'AT', sans-serif; font-size: 24px; font-weight: 600; color: #99f6e4; }}
  .chips {{ display: flex; flex-wrap: wrap; gap: 14px; padding-top: 26px; border-top: 1px solid rgba(255, 255, 255, 0.12); }}
  .chip {{
    padding: 11px 22px; border-radius: 12px; font-size: 19px; font-weight: 700; color: #f1f5f9;
    background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.14);
  }}
  .chip--em {{ background: rgba(16, 185, 129, 0.18); border-color: rgba(52, 211, 153, 0.42); color: #a7f3d0; }}
</style>
</head>
<body>
  <div class="frame">
    <div class="accent-bar"></div>
    <div class="top-row">
      <div class="pill">Tamil Nadu · Independent Career Community</div>
      <div class="domain">velaipechu.com</div>
    </div>
    <div class="hero">
      <div class="emblem-wrap">{vp_emblem_svg(172, full_bleed=False, uid='cov')}</div>
      <div class="copy">
        <div class="wordmark"><span class="ta">வேலை</span><span class="en">Pechu</span></div>
        <div class="tagline">Public Job Requests, Layoff Support &amp; Free India Salary Calculators</div>
        <div class="ta-sub">தமிழ்நாடு வேலைத் தேவைகள் · பணிநீக்க உதவி · இலவச சம்பள &amp; PF கணக்கீடுகள்</div>
      </div>
    </div>
    <div class="chips">
      <span class="chip chip--em">100% Free · Zero Broker Fees</span>
      <span class="chip">All Tamil Nadu Districts</span>
      <span class="chip">Settlement · PF &amp; TDS · Buyout</span>
      <span class="chip">English + தமிழ்</span>
    </div>
  </div>
</body>
</html>"""

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]

FONT_LATIN = (ROOT / "static" / "fonts" / "plus-jakarta-sans-latin.woff2").as_uri()
FONT_TAMIL = (ROOT / "static" / "fonts" / "anek-tamil-tamil.woff2").as_uri()


class SimpleWS:
    def __init__(self, url: str):
        rest = url[5:]
        host_port, path = rest.split("/", 1)
        host, port = host_port.split(":")
        self.sock = socket.create_connection((host, int(port)), timeout=15)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET /{path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode())
        resp = b""
        while b"\r\n\r\n" not in resp:
            resp += self.sock.recv(4096)
        self.buf = resp.split(b"\r\n\r\n", 1)[1]
        self.msg_id = 0

    def _recv_exact(self, n: int) -> bytes:
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise EOFError("ws closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def send_json(self, obj: dict):
        data = json.dumps(obj).encode()
        mask = os.urandom(4)
        header = bytearray([0x81])
        length = len(data)
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        self.sock.sendall(bytes(header) + masked)

    def recv_frame(self):
        while True:
            b1, b2 = self._recv_exact(2)
            opcode = b1 & 0x0F
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            payload = self._recv_exact(length)
            if opcode == 0x8:
                raise EOFError("ws close")
            if opcode == 0x9:
                continue
            if opcode == 0x1:
                return json.loads(payload.decode())

    def call(self, method: str, params: dict | None = None):
        self.msg_id += 1
        mid = self.msg_id
        self.send_json({"id": mid, "method": method, "params": params or {}})
        while True:
            msg = self.recv_frame()
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(msg["error"])
                return msg.get("result", {})

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


def build_card_html(
    badge: str, kicker: str, headline: str, subline: str, footer_left: str, footer_right: str
) -> str:
    size = "46px" if len(headline) <= 72 else ("41px" if len(headline) <= 92 else "37px")
    return f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
  @font-face {{ font-family: 'PJS'; src: url('{FONT_LATIN}') format('woff2'); font-weight: 400 800; }}
  @font-face {{ font-family: 'AT'; src: url('{FONT_TAMIL}') format('woff2'); font-weight: 400 800; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1200px; height: 630px; overflow: hidden;
    font-family: 'PJS', 'AT', system-ui, sans-serif;
    background: radial-gradient(circle at 86% 14%, rgba(16, 185, 129, 0.24), transparent 44%),
                radial-gradient(circle at 12% 92%, rgba(15, 118, 110, 0.22), transparent 48%),
                linear-gradient(135deg, #071210 0%, #0d1f1c 58%, #091714 100%);
    color: #f8faf9;
  }}
  .card {{
    position: relative; width: 1200px; height: 630px;
    padding: 52px 64px 48px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .accent-bar {{
    position: absolute; top: 0; left: 0; right: 0; height: 8px;
    background: linear-gradient(90deg, #10b981 0%, #34d399 45%, #0f766e 100%);
  }}
  .top {{ display: flex; align-items: center; justify-content: space-between; }}
  .brand {{ display: inline-flex; align-items: center; gap: 14px; font-size: 28px; font-weight: 800; letter-spacing: -0.02em; }}
  .brand-mark {{
    width: 48px; height: 48px; border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    overflow: hidden;
  }}
  .brand-mark svg {{ display: block; width: 100%; height: 100%; }}
  .brand-ta {{ font-family: 'AT', sans-serif; color: #ffffff; }}
  .brand-en {{ color: #34d399; }}
  .pill {{
    display: inline-flex; align-items: center; gap: 10px;
    padding: 10px 20px; border-radius: 999px;
    background: rgba(16, 185, 129, 0.14); border: 1.5px solid rgba(52, 211, 153, 0.45);
    color: #6ee7b7; font-size: 18px; font-weight: 800; letter-spacing: 0.04em; text-transform: uppercase;
  }}
  .mid {{ display: flex; flex-direction: column; gap: 18px; max-width: 1040px; }}
  .kicker-row {{ display: flex; align-items: center; gap: 14px; }}
  .company-chip {{
    padding: 7px 16px; border-radius: 8px; background: #10b981; color: #04211c;
    font-size: 18px; font-weight: 800; letter-spacing: 0.01em;
  }}
  .kicker {{ color: #99f6e4; font-size: 19px; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase; }}
  h1 {{ font-size: {size}; line-height: 1.18; font-weight: 800; letter-spacing: -0.025em; color: #ffffff; }}
  .sub {{
    font-size: 23px; line-height: 1.45; color: rgba(241, 245, 243, 0.8); max-width: 980px;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
  }}
  .foot {{
    display: flex; align-items: center; justify-content: space-between; padding-top: 22px;
    border-top: 1px solid rgba(255, 255, 255, 0.14); font-size: 20px; color: rgba(241, 245, 243, 0.72); font-weight: 600;
  }}
  .foot-right {{ color: #34d399; font-weight: 800; }}
</style>
</head>
<body>
  <div class="card">
    <div class="accent-bar"></div>
    <div class="top">
      <div class="brand">
        <div class="brand-mark">{vp_emblem_svg(48, full_bleed=False, uid='card')}</div>
        <div><span class="brand-ta">வேலை</span><span class="brand-en">Pechu</span></div>
      </div>
      <div class="pill">{html.escape(badge)}</div>
    </div>
    <div class="mid">
      <div class="kicker-row">
        <span class="company-chip">{html.escape(kicker)}</span>
        <span class="kicker">Tamil Nadu &amp; India Career Desk</span>
      </div>
      <h1>{html.escape(headline)}</h1>
      <p class="sub">{html.escape(subline)}</p>
    </div>
    <div class="foot">
      <span>{html.escape(footer_left)}</span>
      <span class="foot-right">{html.escape(footer_right)}</span>
    </div>
  </div>
</body>
</html>"""


def main() -> int:
    chrome = next((p for p in CHROME_CANDIDATES if Path(p).exists()), None)
    if not chrome:
        raise RuntimeError("Chrome/Edge not found")

    cards = []
    for item in LAYOFF_NEWS:
        cards.append(
            (
                OG_NEWS_DIR / f"{item['slug']}.jpg",
                build_card_html(
                    badge=item["cat_en"],
                    kicker=item["company"],
                    headline=item["title_en"],
                    subline=item["summary_en"],
                    footer_left=f"{item['dateline_en']} · {format_news_date(item['published'], 'en')} · Verified Sources",
                    footer_right="velaipechu.com/layoff/news/",
                ),
            )
        )

    cards.extend(
        [
            (
                OG_DIR / "pf-calculator.jpg",
                build_card_html(
                    badge="Free India Tool",
                    kicker="EPFO · Section 192A",
                    headline="PF Withdrawal & TDS Tax Calculator (2026 Rules)",
                    subline="Updated for EPF Scheme 2026: check 75% Form 31 advance vs 12-month full claim, 5-year service rule & Section 192A TDS (10%/20%).",
                    footer_left="Private · Zero Data Saved · English & Tamil",
                    footer_right="velaipechu.com/layoff/pf-calculator/",
                ),
            ),
            (
                OG_DIR / "notice-buyout.jpg",
                build_card_html(
                    badge="Free India Tool",
                    kicker="Notice Pay · Tax Rule",
                    headline="Notice Period Buyout & Tax Calculator (Basic vs Gross)",
                    subline="Compare notice recovery on Basic vs Gross salary, understand Indian Form 16 tax rules, and copy a ready HR waiver script.",
                    footer_left="Private · Zero Data Saved · English & Tamil",
                    footer_right="velaipechu.com/layoff/notice-buyout/",
                ),
            ),
            (
                OG_DIR / "layoff-tracker.jpg",
                build_card_html(
                    badge="Live Sector Index",
                    kicker="India & Tamil Nadu",
                    headline="India & Tamil Nadu Layoff & Hiring Shift Tracker",
                    subline="Track bench tightening, restructuring, and active GCC / EV hiring across Chennai OMR, Coimbatore, Madurai, Hosur, and Tiruppur.",
                    footer_left="Updated Desk Index · Direct Links to Briefings",
                    footer_right="velaipechu.com/layoff/tracker/",
                ),
            ),
            (
                OG_DIR / "layoff-stories.jpg",
                build_card_html(
                    badge="Community Board",
                    kicker="Layoff Stories",
                    headline="Real Tamil Nadu Layoff Stories & Comeback Experiences",
                    subline="Read honest layoff experiences from Chennai, Coimbatore, Madurai & Hosur — share yours anonymously and support each other.",
                    footer_left="Free · Optional Anonymous Posting · Public Support",
                    footer_right="velaipechu.com/layoff/stories/",
                ),
            ),
            (
                OG_DIR / "settlement-calculator.jpg",
                build_card_html(
                    badge="Free India Tool",
                    kicker="Final Settlement · Gratuity",
                    headline="Final Settlement, Gratuity & Savings Calculator (India)",
                    subline="Estimate notice pay, unused earned leave cash, 15/26 gratuity, and how many months your savings cover rent & EMIs.",
                    footer_left="Private · Zero Data Saved · English & Tamil",
                    footer_right="velaipechu.com/layoff/settlement/",
                ),
            ),
            (
                OG_DIR / "scam-check.jpg",
                build_card_html(
                    badge="Free Safety Tool",
                    kicker="Fake HR · Job Scam Check",
                    headline="Free Fake Job & WhatsApp HR Message Checker (Tamil Nadu)",
                    subline="Paste any suspicious WhatsApp, Telegram, or email job offer to spot registration fees, fake Gmail HR IDs & OTP traps.",
                    footer_left="Private · Messages Never Saved · English & Tamil",
                    footer_right="velaipechu.com/layoff/scam-check/",
                ),
            ),
            (
                OG_DIR / "hr-decoder.jpg",
                build_card_html(
                    badge="Free Exit Guide",
                    kicker="HR Phrases · Sample Emails",
                    headline="HR Layoff Words Explained & Copy-Paste Sample Emails",
                    subline="Plain meanings of 'resign yourself', '14-day PIP', and 'garden leave' plus ready-to-send emails for HR & PF delays.",
                    footer_left="One-Tap Copy · Plain Indian English & Tamil",
                    footer_right="velaipechu.com/layoff/decoder/",
                ),
            ),
            (
                OG_DIR / "ctc-calculator.jpg",
                build_card_html(
                    badge="Free Salary Tool",
                    kicker="2026 EPFO ₹25,000 Ceiling",
                    headline="Annual CTC to Monthly In-Hand Salary Calculator (India)",
                    subline="Break down fixed pay, variable bonus, and employee PF updated for the Code on Wages 50% Basic & ₹25,000 EPFO ceiling.",
                    footer_left="Private · Zero Data Saved · English & Tamil",
                    footer_right="velaipechu.com/tools/ctc/",
                ),
            ),
        ]
    )

    tmp_profile = Path(tempfile.mkdtemp(prefix="vp_og_"))
    port = 9231
    proc = subprocess.Popen(
        [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={tmp_profile}",
            "--window-size=1200,630",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        ws_url = None
        for _ in range(40):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=1) as r:
                    tabs = json.loads(r.read())
                    for t in tabs:
                        if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                            ws_url = t["webSocketDebuggerUrl"]
                            break
                if ws_url:
                    break
            except Exception:
                time.sleep(0.25)
        if not ws_url:
            raise RuntimeError("CDP did not come up")

        ws = SimpleWS(ws_url)
        ws.call("Page.enable")

        def _capture_png(markup: str, width: int, height: int, out_path: Path):
            ws.call(
                "Emulation.setDeviceMetricsOverride",
                {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": False},
            )
            html_file = tmp_profile / "asset.html"
            html_file.write_text(markup, encoding="utf-8")
            ws.call("Page.navigate", {"url": html_file.as_uri()})
            time.sleep(0.25)
            shot = ws.call("Page.captureScreenshot", {"format": "png", "fromSurface": True})
            with Image.open(io.BytesIO(base64.b64decode(shot["data"]))) as im:
                pal = im.convert("RGB").quantize(
                    colors=256,
                    method=Image.Quantize.MEDIANCUT,
                    dither=Image.Dither.FLOYDSTEINBERG,
                )
                pal.save(out_path, format="PNG", optimize=True, compress_level=9)

        def _capture_progressive_jpg(markup: str, width: int, height: int, out_path: Path, quality: int = 84):
            ws.call(
                "Emulation.setDeviceMetricsOverride",
                {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": False},
            )
            html_file = tmp_profile / "card.html"
            html_file.write_text(markup, encoding="utf-8")
            ws.call("Page.navigate", {"url": html_file.as_uri()})
            time.sleep(0.32)
            shot = ws.call("Page.captureScreenshot", {"format": "png", "fromSurface": True})
            with Image.open(io.BytesIO(base64.b64decode(shot["data"]))) as im:
                im.convert("RGB").save(
                    out_path, format="JPEG", quality=quality, optimize=True, progressive=True
                )

        # 1. Master raster logos (full-bleed obsidian for circular YouTube/WhatsApp/Google & iOS masks)
        _capture_png(build_logo_html(512), 512, 512, STATIC_DIR / "logo.png")
        _capture_png(build_logo_html(180), 180, 180, STATIC_DIR / "apple-touch-icon.png")

        # 2. Site-wide default OG cover (1280x720 progressive JPEG)
        _capture_progressive_jpg(build_og_cover_html(), 1280, 720, STATIC_DIR / "og-cover.jpg", quality=85)

        # 3. All 1200x630 news + tool OG/Discover cards (progressive JPEG)
        for out_path, markup in cards:
            _capture_progressive_jpg(markup, 1200, 630, out_path, quality=84)

        ws.close()
        print(f"Generated logo.png, apple-touch-icon.png, og-cover.jpg + {len(cards)} OG/Discover cards")
        return 0
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp_profile, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
