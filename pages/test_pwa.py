"""Tests for lightweight PWA manifest, icons, service worker, offline page, and install prompt."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles import finders
from django.test import SimpleTestCase, TestCase
from PIL import Image

ROOT = Path(settings.BASE_DIR)
STATIC_DIR = ROOT / "static"


class PWAManifestAndAssetsTests(SimpleTestCase):
    def test_webmanifest_meets_android_chrome_installability_requirements(self):
        manifest_path = STATIC_DIR / "site.webmanifest"
        self.assertTrue(manifest_path.exists())
        data = json.loads(manifest_path.read_text(encoding="utf-8"))

        self.assertEqual(data["id"], "/")
        self.assertEqual(data["start_url"], "/")
        self.assertEqual(data["scope"], "/")
        self.assertEqual(data["display"], "standalone")
        self.assertEqual(data["theme_color"], "#0b1715")
        self.assertEqual(data["background_color"], "#0b1715")
        self.assertTrue(data["name"])
        self.assertTrue(data["short_name"])

        icons = data.get("icons") or []
        by_key = {(i["sizes"], i.get("purpose", "any")): i for i in icons}
        self.assertIn(("192x192", "any"), by_key)
        self.assertIn(("512x512", "any"), by_key)
        self.assertIn(("512x512", "maskable"), by_key)

        for icon in icons:
            self.assertNotIn(" ", icon.get("purpose", "any"), "Do not combine any and maskable in one entry")
            rel = icon["src"].removeprefix("/static/")
            found = finders.find(rel)
            self.assertIsNotNone(found, f"Missing manifest icon: {icon['src']}")
            w, h = (int(n) for n in icon["sizes"].split("x"))
            with Image.open(found) as im:
                self.assertEqual(im.format, "PNG")
                self.assertEqual(im.size, (w, h), icon["src"])

        self.assertLessEqual((STATIC_DIR / "icon-192.png").stat().st_size, 25_000)
        self.assertLessEqual((STATIC_DIR / "icon-maskable-512.png").stat().st_size, 80_000)

        shortcuts = data.get("shortcuts") or []
        self.assertGreaterEqual(len(shortcuts), 3)
        for sc in shortcuts:
            self.assertTrue(sc["url"].startswith("/"))
            self.assertTrue(sc["name"])

        from whitenoise.media_types import MediaTypes

        mt = MediaTypes(extra_types=getattr(settings, "WHITENOISE_MIMETYPES", None))
        self.assertEqual(mt.get_type("site.webmanifest"), "application/manifest+json")

    def test_pwa_js_under_budget_and_passes_node_runtime_tests(self):
        pwa_js = STATIC_DIR / "js" / "pwa.js"
        self.assertTrue(pwa_js.exists())
        raw = pwa_js.read_bytes()
        self.assertLessEqual(len(raw), 3_800, f"pwa.js exceeded 3.8 KB budget: {len(raw)} B")

        node = shutil.which("node")
        if not node:
            self.skipTest("node binary not available")

        chk = subprocess.run([node, "--check", str(pwa_js)], capture_output=True, text=True, check=False)
        self.assertEqual(chk.returncode, 0, chk.stderr)

        harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.argv[1], "utf8");

function boot({ standalone = false, ua = "Mozilla/5.0 (Linux; Android 14) Chrome/125.0", platform = "Linux", maxTouchPoints = 5, dismissedAt = null } = {}) {
  const store = new Map();
  if (dismissedAt !== null) store.set("vp_pwa_dismissed_v1", String(dismissedAt));
  const winEv = {};
  let swReg = null;
  let timers = [];
  let activeScroll = 0;
  const makeEl = () => ({
    hidden: true,
    attrs: {},
    listeners: {},
    setAttribute(k, v) { this.attrs[k] = v; },
    addEventListener(ev, fn) { (this.listeners[ev] ||= []).push(fn); },
    click() { (this.listeners.click || []).forEach((fn) => fn()); },
  });
  const bar = makeEl();
  const barInstall = makeEl();
  const barDismiss = makeEl();
  const footerWrap = makeEl();
  const footerBtn = makeEl();
  const iosTip = makeEl();
  const map = {
    "[data-pwa-bar]": bar,
    "[data-pwa-install]": barInstall,
    "[data-pwa-dismiss]": barDismiss,
    "[data-pwa-footer]": footerWrap,
    "[data-pwa-footer-btn]": footerBtn,
    "[data-pwa-ios-tip]": iosTip,
  };
  const ctx = {
    Boolean, Number, String, Date,
    navigator: {
      userAgent: ua,
      platform,
      maxTouchPoints,
      standalone: false,
      serviceWorker: {
        register: (url, opts) => { swReg = { url, opts }; return Promise.resolve(); },
      },
    },
    window: {
      scrollY: 0,
      navigator: { standalone: false },
      matchMedia: (q) => ({ matches: standalone && q.includes("standalone") }),
      localStorage: {
        getItem: (k) => (store.has(k) ? store.get(k) : null),
        setItem: (k, v) => { store.set(k, String(v)); },
      },
      setTimeout: (fn) => { timers.push(fn); return timers.length; },
      clearTimeout: (id) => { if (id > 0) timers[id - 1] = null; },
      addEventListener: (ev, fn) => {
        if (ev === "scroll") activeScroll += 1;
        (winEv[ev] ||= []).push(fn);
      },
      removeEventListener: (ev, fn) => {
        if (!winEv[ev]) return;
        const idx = winEv[ev].indexOf(fn);
        if (idx >= 0) {
          winEv[ev].splice(idx, 1);
          if (ev === "scroll") activeScroll -= 1;
        }
      },
    },
    document: {
      readyState: "complete",
      querySelector: (sel) => map[sel] || null,
    },
  };
  vm.runInNewContext(code, ctx);
  return {
    bar, barInstall, barDismiss, footerWrap, footerBtn, iosTip, winEv, store, ctx,
    getSwReg: () => swReg,
    flushTimers: () => { timers.forEach((fn) => { if (fn) fn(); }); },
    getActiveScroll: () => activeScroll,
  };
}

// 1. Android Chrome normal flow: footer shows right away, floating bar waits for gentle timer/scroll, then installs once
{
  const app = boot();
  const sw = app.getSwReg();
  if (!sw || sw.url !== "/sw.js" || sw.opts.scope !== "/") throw new Error("SW did not register at root scope");
  if (!app.bar.hidden || !app.footerWrap.hidden) throw new Error("Install UI must start hidden");
  let prevented = false, prompted = 0;
  app.winEv.beforeinstallprompt.forEach((fn) => fn({
    preventDefault: () => { prevented = true; },
    prompt: () => { prompted += 1; },
    userChoice: Promise.resolve({ outcome: "accepted" }),
  }));
  if (!prevented || app.footerWrap.hidden) throw new Error("beforeinstallprompt did not reveal footer button");
  if (!app.bar.hidden) throw new Error("Floating bar should wait for timer or scroll instead of blocking first paint");
  app.flushTimers();
  if (app.bar.hidden || app.getActiveScroll() !== 0) throw new Error("Timer reveal did not show bar and detach scroll listener");
  app.barInstall.click();
  if (prompted !== 1 || !app.bar.hidden || !app.footerWrap.hidden) throw new Error("Install click did not invoke prompt once and hide");
  app.footerBtn.click();
  if (prompted !== 1) throw new Error("prompt() was called twice");
}

// 2. Scroll past 120px reveals floating bar early and detaches listener; dismiss sets 14-day cooldown
{
  const app = boot();
  app.winEv.beforeinstallprompt.forEach((fn) => fn({ preventDefault() {}, prompt() {} }));
  app.ctx.window.scrollY = 200;
  (app.winEv.scroll || []).slice().forEach((fn) => fn());
  if (app.bar.hidden || app.getActiveScroll() !== 0) throw new Error("Scroll did not reveal bar and detach scroll listener");
  app.barDismiss.click();
  if (!app.bar.hidden) throw new Error("Dismiss did not hide bar");
  const saved = app.store.get("vp_pwa_dismissed_v1");
  if (!saved) throw new Error("Dismiss did not record timestamp");

  const nextVisit = boot({ dismissedAt: Number(saved) });
  nextVisit.winEv.beforeinstallprompt.forEach((fn) => fn({ preventDefault() {}, prompt() {} }));
  nextVisit.flushTimers();
  if (!nextVisit.bar.hidden) throw new Error("Bar re-appeared during 14-day cooldown");
  if (nextVisit.footerWrap.hidden) throw new Error("Footer install button should remain available");
}

// 3. pagehide cleans up pending reveal timer and scroll listener
{
  const app = boot();
  app.winEv.beforeinstallprompt.forEach((fn) => fn({ preventDefault() {}, prompt() {} }));
  app.winEv.pagehide.forEach((fn) => fn());
  if (app.getActiveScroll() !== 0) throw new Error("pagehide leaked scroll listener");
}

// 3. Standalone installed mode keeps all install UI hidden
{
  const app = boot({ standalone: true });
  if (app.winEv.beforeinstallprompt) throw new Error("Standalone should not bind install prompt");
  if (!app.bar.hidden || !app.footerWrap.hidden) throw new Error("Standalone should stay hidden");
}

// 4. iOS Safari shows only subtle footer button and toggles inline tip
{
  const app = boot({
    ua: "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",
    platform: "iPhone",
  });
  if (!app.bar.hidden) throw new Error("iOS should not show floating Android install bar");
  if (app.footerWrap.hidden) throw new Error("iOS should reveal subtle footer button");
  if (!app.iosTip.hidden) throw new Error("iOS tip should start hidden");
  app.footerBtn.click();
  if (app.iosTip.hidden || app.footerBtn.attrs["aria-expanded"] !== "true") throw new Error("iOS tip did not open");
  app.footerBtn.click();
  if (!app.iosTip.hidden || app.footerBtn.attrs["aria-expanded"] !== "false") throw new Error("iOS tip did not close");
}
"""
        res = subprocess.run([node, "-e", harness, str(pwa_js)], capture_output=True, text=True, check=False)
        self.assertEqual(res.returncode, 0, f"pwa.js runtime test failed:\n{res.stderr}")


class PWAEndpointsAndTemplatesTests(TestCase):
    def test_service_worker_endpoint_headers_and_js_syntax(self):
        res = self.client.get("/sw.js", HTTP_HOST="velaipechu.com")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res["Content-Type"], "application/javascript; charset=utf-8")
        self.assertEqual(res["Service-Worker-Allowed"], "/")
        self.assertIn("no-cache", res["Cache-Control"])
        self.assertIn("no-store", res["Cache-Control"])
        self.assertEqual(res["X-Robots-Tag"], "noindex, nofollow")

        body = res.content.decode("utf-8")
        self.assertIn('"/offline/"', body)
        self.assertIn('cache: "reload"', body)
        self.assertIn('"/admin/"', body)
        self.assertIn('"/accounts/"', body)
        self.assertIn('req.mode !== "navigate"', body)

        node = shutil.which("node")
        if node:
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tmp:
                tmp.write(body)
                tmp_path = Path(tmp.name)
            try:
                chk = subprocess.run([node, "--check", str(tmp_path)], capture_output=True, text=True, check=False)
                self.assertEqual(chk.returncode, 0, f"sw.js syntax error: {chk.stderr}")
            finally:
                tmp_path.unlink(missing_ok=True)

    def test_offline_page_is_self_contained_bilingual_and_noindex(self):
        res = self.client.get("/offline/", HTTP_HOST="velaipechu.com")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res["X-Robots-Tag"], "noindex, nofollow")
        html = res.content.decode("utf-8")
        self.assertIn('name="robots" content="noindex, nofollow"', html)
        self.assertIn("You are offline", html)
        self.assertIn("இணைய இணைப்பு இல்லை", html)
        self.assertIn("vp-retry", html)
        self.assertNotIn("{{", html)
        self.assertNotIn("{%", html)

    def test_robots_txt_disallows_offline_and_service_worker(self):
        res = self.client.get("/robots.txt", HTTP_HOST="velaipechu.com")
        self.assertEqual(res.status_code, 200)
        text = res.content.decode("utf-8")
        self.assertIn("Disallow: /offline/", text)
        self.assertIn("Disallow: /sw.js", text)

    def test_base_template_wires_pwa_meta_script_and_bilingual_install_controls(self):
        en = self.client.get("/", HTTP_HOST="velaipechu.com")
        self.assertEqual(en.status_code, 200)
        self.assertContains(en, 'rel="manifest"')
        self.assertContains(en, 'name="mobile-web-app-capable" content="yes"')
        self.assertContains(en, 'name="apple-mobile-web-app-capable" content="yes"')
        self.assertContains(en, "js/pwa.js")
        self.assertContains(en, "data-pwa-bar")
        self.assertContains(en, "data-pwa-footer")
        self.assertContains(en, "Install வேலைPechu")

        ta = self.client.get("/?lang=ta", HTTP_HOST="velaipechu.com")
        self.assertEqual(ta.status_code, 200)
        self.assertContains(ta, "வேலைPechu ஆப் நிறுவு")
        self.assertContains(ta, "நிறுவு")
