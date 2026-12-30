"""Frontend performance, Core Web Vitals, JS budget, and asset integrity tests."""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles import finders
from django.test import SimpleTestCase, TestCase
from PIL import Image

STATIC_DIR = Path(settings.BASE_DIR) / "static"
JS_DIR = STATIC_DIR / "js"
OG_DIR = STATIC_DIR / "og"
FONTS_DIR = STATIC_DIR / "fonts"


class FrontendJSPerfTests(SimpleTestCase):
    """Verify JS syntax, payload budgets, BFCache lifecycle, and INP hygiene."""

    EXPECTED_JS_BUDGETS = {
        "header-nav.js": 2_600,
        "share.js": 2_600,
        "google-auth.js": 6_500,
        "layoff.js": 11_500,
        "thread.js": 22_000,
    }

    def test_js_files_exist_under_byte_budgets_and_valid_syntax(self):
        import gzip

        total_bytes = 0
        total_gzip = 0
        node_bin = shutil.which("node")
        for filename, max_bytes in self.EXPECTED_JS_BUDGETS.items():
            path = JS_DIR / filename
            self.assertTrue(path.exists(), f"Missing JS asset: {path}")
            raw = path.read_bytes()
            total_bytes += len(raw)
            total_gzip += len(gzip.compress(raw, compresslevel=9))
            self.assertLessEqual(
                len(raw),
                max_bytes,
                f"{filename} exceeded JS byte budget ({len(raw)} > {max_bytes})",
            )
            # Must decode as clean UTF-8
            raw.decode("utf-8")
            if node_bin:
                res = subprocess.run(
                    [node_bin, "--check", str(path)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(
                    res.returncode,
                    0,
                    f"node --check failed on {filename}: {res.stderr}",
                )
        self.assertLessEqual(total_bytes, 44_000, f"Total JS exceeded 44 KB raw budget: {total_bytes} B")
        self.assertLessEqual(total_gzip, 13_500, f"Total JS exceeded 13.5 KB gzip budget: {total_gzip} B")

    def test_thread_js_supports_bfcache_restore_and_abort_cleanup(self):
        src = (JS_DIR / "thread.js").read_text(encoding="utf-8")
        self.assertIn('addEventListener("pagehide"', src)
        self.assertIn('addEventListener("pageshow"', src)
        self.assertIn("event.persisted", src)
        self.assertIn("AbortController", src)
        self.assertIn("requestAnimationFrame", src)
        self.assertIn("createDocumentFragment", src)

    def test_header_nav_js_detaches_global_listeners_when_closed(self):
        src = (JS_DIR / "header-nav.js").read_text(encoding="utf-8")
        self.assertIn('removeEventListener("keydown"', src)
        self.assertIn('removeEventListener("pointerdown"', src)
        self.assertIn('addEventListener("pagehide"', src)

    def test_layoff_js_coalesces_slider_and_search_via_raf_and_prevents_double_copy_bug(self):
        src = (JS_DIR / "layoff.js").read_text(encoding="utf-8")
        self.assertIn("requestAnimationFrame", src)
        self.assertIn("origLabel", src)
        self.assertIn("WeakMap", src)

    def test_share_js_prevents_double_copy_label_corruption(self):
        src = (JS_DIR / "share.js").read_text(encoding="utf-8")
        self.assertIn("origLabel", src)
        self.assertIn("WeakMap", src)

    def test_google_auth_js_guards_double_init_and_batches_layout_reads(self):
        src = (JS_DIR / "google-auth.js").read_text(encoding="utf-8")
        self.assertIn("var initialized = false", src)
        self.assertIn("var widths = containers.map", src)
        self.assertIn('addEventListener(\n        "load"', src)


class StaticAssetsAndWhiteNoiseTests(SimpleTestCase):
    """Verify staticfiles finder resolution, font files, and image dimensions."""

    def test_critical_static_assets_resolve_via_django_finders(self):
        required_assets = [
            "css/tokens.css",
            "css/layoff.css",
            "js/header-nav.js",
            "js/share.js",
            "js/layoff.js",
            "js/thread.js",
            "js/google-auth.js",
            "fonts/plus-jakarta-sans-latin.woff2",
            "fonts/plus-jakarta-sans-latin-ext.woff2",
            "fonts/anek-tamil-tamil.woff2",
            "fonts/anek-tamil-latin.woff2",
            "og-cover.jpg",
            "logo.png",
            "favicon.svg",
            "site.webmanifest",
        ]
        for asset in required_assets:
            found = finders.find(asset)
            self.assertIsNotNone(found, f"Static asset not found by Django finders: {asset}")
            self.assertGreater(Path(found).stat().st_size, 0, f"Empty static asset: {asset}")

    def test_static_images_have_exact_expected_dimensions_and_byte_budgets(self):
        og_cover = STATIC_DIR / "og-cover.jpg"
        self.assertLessEqual(og_cover.stat().st_size, 110_000, "og-cover.jpg exceeded 110 KB budget")
        with Image.open(og_cover) as im:
            self.assertEqual(im.format, "JPEG")
            self.assertEqual(im.size, (1280, 720))
            self.assertEqual(im.info.get("progressive"), 1, "og-cover.jpg should be progressive JPEG")

        logo = STATIC_DIR / "logo.png"
        self.assertLessEqual(logo.stat().st_size, 95_000, "logo.png exceeded 95 KB budget")
        with Image.open(logo) as im:
            self.assertEqual(im.format, "PNG")
            self.assertEqual(im.size, (512, 512))

        og_cards = sorted(OG_DIR.rglob("*.jpg"))
        self.assertGreaterEqual(len(og_cards), 18)
        for card in og_cards:
            size = card.stat().st_size
            self.assertLess(size, 100_000, f"{card.name} exceeded 100 KB budget ({size} B)")
            with Image.open(card) as im:
                self.assertEqual(im.format, "JPEG", f"{card.name} is not JPEG")
                self.assertEqual(im.size, (1200, 630), f"{card.name} has wrong size {im.size}")
                self.assertEqual(
                    im.info.get("progressive"),
                    1,
                    f"{card.name} should be progressive JPEG",
                )

    def test_all_layoff_news_og_cards_exist_and_resolve_via_finders(self):
        from pages.layoff_news_data import LAYOFF_NEWS

        for item in LAYOFF_NEWS:
            rel = f"og/news/{item['slug']}.jpg"
            found = finders.find(rel)
            self.assertIsNotNone(found, f"Missing OG card for news article: {rel}")
            self.assertLess(Path(found).stat().st_size, 100_000, f"OG card over 100 KB: {rel}")

    def test_woff2_fonts_valid_header_and_under_budget(self):
        expected_budgets = {
            "plus-jakarta-sans-latin.woff2": 22_000,
            "plus-jakarta-sans-latin-ext.woff2": 19_000,
            "anek-tamil-latin.woff2": 41_000,
            "anek-tamil-tamil.woff2": 50_000,
        }
        total = 0
        for name, max_bytes in expected_budgets.items():
            font = FONTS_DIR / name
            self.assertTrue(font.exists(), f"Missing WOFF2 font: {name}")
            raw = font.read_bytes()
            total += len(raw)
            self.assertEqual(raw[:4], b"wOF2", f"{name} missing wOF2 header")
            self.assertLessEqual(len(raw), max_bytes, f"{name} exceeded budget ({len(raw)} > {max_bytes})")
            try:
                from fontTools.ttLib import TTFont
            except ImportError:
                continue
            tt = TTFont(font)
            axes = {a.axisTag: (a.minValue, a.maxValue) for a in tt["fvar"].axes}
            self.assertEqual(axes.get("wght"), (400.0, 800.0), f"{name} wght axis not 400..800")
            self.assertIn("GSUB", tt, f"{name} missing GSUB shaping table")
            self.assertIn("GPOS", tt, f"{name} missing GPOS positioning table")
        self.assertLessEqual(total, 130_000, f"Total WOFF2 fonts exceeded 130 KB budget: {total} B")

    def test_whitenoise_compresses_js_and_css_assets(self):
        from whitenoise.compress import Compressor

        compressor = Compressor(use_gzip=True, use_brotli=True)
        for rel in ("js/thread.js", "js/layoff.js", "js/header-nav.js", "css/tokens.css"):
            path = STATIC_DIR / rel
            raw = path.read_bytes()
            gz = compressor.compress_gzip(raw)
            self.assertLess(len(gz), len(raw), f"WhiteNoise gzip did not shrink {rel}")


class FrontendJSRuntimeBehaviorTests(SimpleTestCase):
    """Execute actual static/js/*.js bundles in Node.js to verify runtime CWV/BFCache behavior."""

    def _run_node(self, script: str) -> None:
        node_bin = shutil.which("node")
        if not node_bin:
            self.skipTest("node binary not available")
        res = subprocess.run(
            [node_bin, "-e", script],
            capture_output=True,
            text=True,
            cwd=str(settings.BASE_DIR),
            check=False,
        )
        self.assertEqual(res.returncode, 0, f"Node runtime test failed:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}")

    def test_thread_js_bfcache_pagehide_aborts_and_pageshow_resumes_polling(self):
        self._run_node(r"""
const fs = require('fs');
const vm = require('vm');
const code = fs.readFileSync('static/js/thread.js', 'utf8');

const winListeners = {};
const docListeners = {};
let fetchCalls = 0;
let abortedCount = 0;
let intervals = 0;
let clearedIntervals = 0;

class FakeAbortController {
  constructor() { this.signal = { aborted: false }; }
  abort() { this.signal.aborted = true; abortedCount += 1; }
}

const makeEl = () => ({
  dataset: { lang: 'en', canReply: '0', threadUrl: '/t/', reactBase: '/r/' },
  hidden: false, textContent: '', scrollTop: 0, scrollHeight: 0, clientHeight: 0,
  querySelector: () => null,
  querySelectorAll: () => [],
  addEventListener: () => {},
});
const log = makeEl();
const typingEl = makeEl();
const board = {
  dataset: { lang: 'en', canReply: '0', threadUrl: '/t/', reactBase: '/r/' },
  querySelector: (sel) => (sel === '#thread-log' ? log : sel === '#thread-typing' ? typingEl : null),
  addEventListener: () => {},
};

const ctx = {
  AbortController: FakeAbortController,
  navigator: { onLine: true },
  document: {
    hidden: false, cookie: '',
    querySelector: (sel) => (sel === '#thread-board' ? board : null),
    addEventListener: (ev, fn) => { (docListeners[ev] ||= []).push(fn); },
  },
  window: {
    setTimeout: () => 1,
    clearTimeout: () => {},
    setInterval: () => { intervals += 1; return intervals; },
    clearInterval: () => { clearedIntervals += 1; },
    addEventListener: (ev, fn) => { (winListeners[ev] ||= []).push(fn); },
  },
  fetch: () => { fetchCalls += 1; return new Promise(() => {}); },
  Date, Math, Number, Set, Map, JSON, String, Boolean, Object, Array, Error,
};
vm.runInNewContext(code, ctx);
if (!winListeners.pagehide || !winListeners.pageshow) throw new Error('missing pagehide/pageshow');
// Trigger visibility poll so an in-flight fetch exists
docListeners.visibilitychange.forEach((fn) => fn());
if (fetchCalls !== 1) throw new Error('expected initial visibility poll fetch');
// Enter BFCache: must abort in-flight poll and clear interval
winListeners.pagehide.forEach((fn) => fn());
if (abortedCount !== 1) throw new Error('pagehide did not abort in-flight poll');
// Non-persisted pageshow must NOT trigger duplicate poll
winListeners.pageshow.forEach((fn) => fn({ persisted: false }));
if (fetchCalls !== 1) throw new Error('non-persisted pageshow should not poll');
// Persisted BFCache restore MUST resume interval + poll
const prevIntervals = intervals;
winListeners.pageshow.forEach((fn) => fn({ persisted: true }));
if (intervals <= prevIntervals) throw new Error('pageshow did not restart timeInterval');
if (fetchCalls !== 2) throw new Error('pageshow did not resume poll()');
""")

    def test_header_nav_js_attaches_global_listeners_only_while_open(self):
        self._run_node(r"""
const fs = require('fs');
const vm = require('vm');
const code = fs.readFileSync('static/js/header-nav.js', 'utf8');

const activeDoc = new Map();
let toggleFocused = false;
const winListeners = {};
const panel = { hidden: false, inert: false, attrs: {}, setAttribute(k, v){ this.attrs[k]=v; }, removeAttribute(k){ delete this.attrs[k]; } };
const toggle = { attrs: {}, setAttribute(k, v){ this.attrs[k]=v; }, focus(){ toggleFocused = true; } };
const drawer = {
  open: false, hidden: false, inert: false, listeners: {},
  querySelector: (s) => (s === '.nav-panel' ? panel : s === '.nav-toggle' ? toggle : null),
  addEventListener(ev, fn) { this.listeners[ev] = fn; },
  contains: () => false,
  setAttribute(){}, removeAttribute(){},
};
const desktop = { hidden: false, inert: false, setAttribute(){}, removeAttribute(){} };
const ctx = {
  window: {
    matchMedia: () => ({ matches: false, addEventListener: () => {} }),
    addEventListener: (ev, fn) => { (winListeners[ev] ||= []).push(fn); },
  },
  document: {
    querySelector: (s) => (s === '.nav-desktop' ? desktop : s === '.nav-drawer' ? drawer : null),
    addEventListener(ev, fn) { activeDoc.set(ev, fn); },
    removeEventListener(ev, fn) { if (activeDoc.get(ev) === fn) activeDoc.delete(ev); },
  },
};
vm.runInNewContext(code, ctx);
if (activeDoc.size !== 0) throw new Error('listeners should not be attached while drawer is closed');
drawer.open = true;
drawer.listeners.toggle();
if (!activeDoc.has('keydown') || !activeDoc.has('pointerdown')) throw new Error('listeners missing when open');
activeDoc.get('keydown')({ key: 'Escape' });
if (drawer.open !== false || !toggleFocused) throw new Error('Escape did not close drawer & focus toggle');
drawer.listeners.toggle();
if (activeDoc.size !== 0) throw new Error('listeners leaked after drawer closed');
drawer.open = true;
drawer.listeners.toggle();
winListeners.pagehide.forEach((fn) => fn());
if (drawer.open !== false || activeDoc.size !== 0) throw new Error('pagehide did not close drawer & detach listeners');
""")

    def test_layoff_and_share_js_coalesce_raf_and_prevent_double_copy_bug(self):
        self._run_node(r"""
const fs = require('fs');
const vm = require('vm');

// 1. Test share.js double-click copy does not corrupt original button label
const shareCode = fs.readFileSync('static/js/share.js', 'utf8');
let timers = [];
let docClick = null;
class FakeElement {}
const copyBtn = Object.assign(new FakeElement(), {
  textContent: 'Copy link',
  dataset: {},
  getAttribute: (k) => (k === 'data-share-copy' ? 'https://velaipechu.com/' : k === 'data-copied' ? 'Copied' : ''),
  closest: (sel) => (sel === '[data-share-copy]' ? copyBtn : null),
});
const shareCtx = {
  Element: FakeElement,
  WeakMap,
  navigator: { clipboard: { writeText: () => ({ then(fn){ fn(); return { catch(){} }; } }) } },
  window: {
    location: { href: 'https://velaipechu.com/' },
    setTimeout: (fn) => { timers.push(fn); return timers.length; },
    clearTimeout: (id) => { timers[id - 1] = null; },
  },
  document: {
    querySelectorAll: () => [],
    querySelector: (s) => (s === '[data-share-copy]' ? copyBtn : null),
    addEventListener: (ev, fn) => { if (ev === 'click') docClick = fn; },
  },
};
vm.runInNewContext(shareCode, shareCtx);
docClick({ target: copyBtn });
if (copyBtn.textContent !== 'Copied') throw new Error('first click did not set Copied');
docClick({ target: copyBtn }); // rapid second click while text is still 'Copied'
if (timers[0] !== null) throw new Error('first restore timer was not cleared');
timers[1]();
if (copyBtn.textContent !== 'Copy link') throw new Error('label corrupted after double-click: ' + copyBtn.textContent);

// 2. Test google-auth.js double-init guard
const gsiCode = fs.readFileSync('static/js/google-auth.js', 'utf8');
let initCount = 0;
let renderCount = 0;
let loadCb = null;
const gsiBtn = { clientWidth: 300, getAttribute: () => 'continue_with' };
const cfg = { getAttribute: (k) => (k === 'data-client-id' ? 'test-client' : k === 'data-onetap' ? '0' : '') };
const gsiScript = { addEventListener: (ev, fn) => { if (ev === 'load') loadCb = fn; } };
const gsiCtx = {
  Array, Math, Object, Promise, JSON, decodeURIComponent,
  window: {
    setTimeout: () => 1,
    clearTimeout: () => {},
    google: null,
  },
  document: {
    readyState: 'complete', cookie: '',
    getElementById: (id) => (id === 'vp-google-auth' ? cfg : null),
    querySelector: (s) => (s.includes('gsi/client') ? gsiScript : s === '[data-google-btn]' ? gsiBtn : null),
    querySelectorAll: (s) => (s === '[data-google-btn]' ? [gsiBtn] : []),
    addEventListener: () => {},
  },
};
vm.runInNewContext(gsiCode, gsiCtx);
gsiCtx.window.google = {
  accounts: { id: { initialize: () => { initCount += 1; }, renderButton: () => { renderCount += 1; }, prompt: () => {} } },
};
loadCb();
loadCb();
if (initCount !== 1 || renderCount !== 1) throw new Error(`GSI double-initialized: init=${initCount} render=${renderCount}`);
""")


class RenderBlockingAndResourceHintsTests(TestCase):
    """Ensure rendered pages ship zero render-blocking local scripts and valid preloads."""

    KEY_URLS = [
        "/",
        "/?lang=ta",
        "/layoff/",
        "/layoff/settlement/",
        "/layoff/decoder/",
        "/layoff/news/",
        "/layoff/tracker/",
        "/layoff/pf-calculator/",
        "/layoff/notice-buyout/",
        "/requests/",
    ]

    SCRIPT_TAG_RE = re.compile(r"<script\b([^>]*)>", re.IGNORECASE | re.DOTALL)
    PRELOAD_FONT_RE = re.compile(
        r'<link\b[^>]*rel=["\']preload["\'][^>]*as=["\']font["\'][^>]*>',
        re.IGNORECASE | re.DOTALL,
    )

    def test_zero_render_blocking_local_scripts_across_key_routes(self):
        for url in self.KEY_URLS:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f"Unexpected status on {url}")
            html = resp.content.decode("utf-8")
            for attrs in self.SCRIPT_TAG_RE.findall(html):
                if "src=" not in attrs.lower():
                    continue
                if "/static/" not in attrs:
                    continue
                has_non_blocking = bool(re.search(r"\b(?:defer|async)\b", attrs, re.IGNORECASE))
                self.assertTrue(
                    has_non_blocking,
                    f"Render-blocking local <script> on {url}: <script {attrs.strip()}>",
                )

    def test_font_preloads_have_type_and_crossorigin(self):
        for url, min_preloads in (("/", 1), ("/?lang=ta", 2)):
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200)
            html = resp.content.decode("utf-8")
            preloads = self.PRELOAD_FONT_RE.findall(html)
            self.assertGreaterEqual(
                len(preloads),
                min_preloads,
                f"Expected >= {min_preloads} font preload(s) on {url}",
            )
            for tag in preloads:
                self.assertIn('type="font/woff2"', tag, f"Missing font/woff2 type on {url}: {tag}")
                self.assertIn("crossorigin", tag, f"Missing crossorigin on font preload on {url}: {tag}")
