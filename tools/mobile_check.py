"""Fast desktop (1366px) & mobile (360px) visual overflow check via local Headless Chrome CDP."""

from __future__ import annotations

import base64
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

from django.conf import settings  # noqa: E402
from django.core.wsgi import get_wsgi_application  # noqa: E402
from seekers.models import JobRequest, LayoffStory  # noqa: E402

CHROME_CANDIDATES = (
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
)


class QuietHandler(WSGIRequestHandler):
    def log_message(self, format, *args):  # noqa: A002
        pass


class ThreadedWSGIServer(ThreadingMixIn, WSGIServer):
    daemon_threads = True
    allow_reuse_address = True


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
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.sock.recv(4096)
        self._buf = buf.split(b"\r\n\r\n", 1)[1]
        self._id = 0

    def _recv_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise EOFError("WebSocket closed")
            self._buf += chunk
        out, self._buf = self._buf[:n], self._buf[n:]
        return out

    def recv(self) -> dict:
        while True:
            b1, b2 = self._recv_exact(2)
            opcode = b1 & 0x0F
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            payload = self._recv_exact(length)
            if opcode == 1:
                return json.loads(payload.decode("utf-8"))
            if opcode == 8:
                raise EOFError("WS close")

    def send(self, method: str, params: dict | None = None) -> dict:
        self._id += 1
        mid = self._id
        data = json.dumps({"id": mid, "method": method, "params": params or {}}).encode()
        mask = os.urandom(4)
        header = bytearray([0x81])
        n = len(data)
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", n))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", n))
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        self.sock.sendall(bytes(header) + masked)
        while True:
            msg = self.recv()
            if msg.get("id") == mid:
                return msg

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


def main() -> int:
    chrome_bin = next((p for p in CHROME_CANDIDATES if Path(p).exists()), None)
    if not chrome_bin:
        print("Error: Chrome or Edge not found.", file=sys.stderr)
        return 1

    if "127.0.0.1" not in settings.ALLOWED_HOSTS:
        settings.ALLOWED_HOSTS.append("127.0.0.1")

    server = ThreadedWSGIServer(("127.0.0.1", 0), QuietHandler)
    server.set_app(get_wsgi_application())
    port = server.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    threading.Thread(target=server.serve_forever, daemon=True).start()

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    dbg_port = sock.getsockname()[1]
    sock.close()

    profile_dir = tempfile.mkdtemp(prefix="vp_mob_")
    chrome = subprocess.Popen(
        [
            chrome_bin,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            f"--remote-debugging-port={dbg_port}",
            f"--user-data-dir={profile_dir}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    first_req = JobRequest.objects.first()
    first_story = LayoffStory.objects.first()
    routes = [
        "/",
        "/?lang=ta",
        "/requests/",
        first_req.get_absolute_url() if first_req else "/requests/",
        "/districts/chennai/",
        "/districts/salem/?lang=ta",
        "/layoff/",
        "/layoff/news/",
        "/layoff/news/tcs-bench-restructuring-employee-guide/",
        "/layoff/tracker/",
        "/layoff/stories/",
        first_story.get_absolute_url() if first_story else "/layoff/stories/",
        "/layoff/settlement/",
        "/layoff/pf-calculator/",
        "/layoff/pf-calculator/?lang=ta",
        "/layoff/notice-buyout/",
        "/layoff/scam-check/",
        "/tools/ctc/",
        "/tools/resume/",
        "/guides/job-scams/",
        "/guides/payslip-terms-meaning-tamil/?lang=ta",
        "/accounts/login/",
    ]
    viewports = ((360, 800, True), (1366, 800, False))
    issues: list[str] = []

    try:
        ws_url = None
        for _ in range(40):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{dbg_port}/json/list", timeout=2) as r:
                    for tab in json.loads(r.read().decode()):
                        if tab.get("type") == "page" and tab.get("webSocketDebuggerUrl"):
                            ws_url = tab["webSocketDebuggerUrl"]
                            break
                if ws_url:
                    break
            except Exception:
                time.sleep(0.2)
        if not ws_url:
            raise RuntimeError("Could not connect to Chrome CDP")

        ws = SimpleWS(ws_url)
        ws.send("Page.enable")
        ws.send("Runtime.enable")

        for w, h, mobile in viewports:
            ws.send(
                "Emulation.setDeviceMetricsOverride",
                {"width": w, "height": h, "deviceScaleFactor": 2 if mobile else 1, "mobile": mobile},
            )
            for path in routes:
                ws.send("Page.navigate", {"url": base_url + path})
                time.sleep(0.35)
                res = ws.send(
                    "Runtime.evaluate",
                    {
                        "expression": "Math.max(0, document.documentElement.scrollWidth - window.innerWidth)",
                        "returnByValue": True,
                    },
                )
                overflow = res.get("result", {}).get("result", {}).get("value", 0) or 0
                if overflow > 1:
                    issues.append(f"{w}x{h} overflow={overflow}px on {path}")
        ws.close()
    finally:
        chrome.terminate()
        try:
            chrome.wait(timeout=5)
        except Exception:
            chrome.kill()
        shutil.rmtree(profile_dir, ignore_errors=True)
        server.shutdown()
        server.server_close()

    total = len(routes) * len(viewports)
    if issues:
        print(f"MOBILE CHECK FAILED ({len(issues)}/{total} checks):")
        for item in issues:
            print(" -", item)
        return 1
    print(f"MOBILE CHECK OK: {total} viewport checks (360px + 1366px) passed with 0px overflow.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
