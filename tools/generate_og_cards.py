"""Generate crisp 1200x630 JPEG Open Graph & Google Discover cards using local Chrome CDP."""

from __future__ import annotations

import base64
import html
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

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pages.layoff_news_data import LAYOFF_NEWS, format_news_date  # noqa: E402

OG_DIR = ROOT / "static" / "og"
OG_NEWS_DIR = OG_DIR / "news"
OG_NEWS_DIR.mkdir(parents=True, exist_ok=True)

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
    width: 46px; height: 46px; border-radius: 12px;
    background: linear-gradient(135deg, #10b981, #0f766e);
    display: flex; align-items: center; justify-content: center;
    font-size: 24px; color: #052e2b; font-weight: 900;
  }}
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
        <div class="brand-mark">VP</div>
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
        ws.call(
            "Emulation.setDeviceMetricsOverride",
            {"width": 1200, "height": 630, "deviceScaleFactor": 1, "mobile": False},
        )
        for out_path, markup in cards:
            html_file = tmp_profile / "card.html"
            html_file.write_text(markup, encoding="utf-8")
            ws.call("Page.navigate", {"url": html_file.as_uri()})
            time.sleep(0.35)
            shot = ws.call(
                "Page.captureScreenshot",
                {"format": "jpeg", "quality": 88, "fromSurface": True},
            )
            out_path.write_bytes(base64.b64decode(shot["data"]))
        ws.close()
        print(f"Generated {len(cards)} OG/Discover cards (1200x630 JPEG)")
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
