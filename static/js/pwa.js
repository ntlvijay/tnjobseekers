(() => {
  const KEY = "vp_pwa_dismissed_v1";
  const COOLDOWN = 14 * 864e5;
  const standalone = () =>
    Boolean(
      (window.matchMedia && window.matchMedia("(display-mode: standalone)").matches) ||
      window.navigator.standalone === true
    );

  const regSw = () => {
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js", { scope: "/" }).catch(() => {});
  };
  if (document.readyState === "complete") regSw();
  else window.addEventListener("load", regSw, { once: true });

  const q = (s) => document.querySelector(s);
  const bar = q("[data-pwa-bar]");
  const barInstall = q("[data-pwa-install]");
  const barDismiss = q("[data-pwa-dismiss]");
  const footerWrap = q("[data-pwa-footer]");
  const footerBtn = q("[data-pwa-footer-btn]");
  const iosTip = q("[data-pwa-ios-tip]");
  if (standalone()) return;

  const isDismissed = () => {
    try {
      const ts = Number(window.localStorage.getItem(KEY) || "0");
      return ts > 0 && Date.now() - ts < COOLDOWN;
    } catch (e) { return false; }
  };
  const setDismissed = () => {
    try { window.localStorage.setItem(KEY, String(Date.now())); } catch (e) {}
  };

  let deferred = null;
  let timer = 0;

  const clearReveal = () => {
    if (timer) { window.clearTimeout(timer); timer = 0; }
    window.removeEventListener("scroll", onScroll);
  };
  const showBar = () => {
    clearReveal();
    if (bar && deferred && !isDismissed()) bar.hidden = false;
  };
  function onScroll() { if ((window.scrollY || 0) > 120) showBar(); }

  const hideAll = () => {
    clearReveal();
    if (bar) bar.hidden = true;
    if (footerWrap) footerWrap.hidden = true;
    if (iosTip) iosTip.hidden = true;
  };

  const install = () => {
    if (!deferred) return;
    const ev = deferred;
    deferred = null;
    hideAll();
    try {
      ev.prompt();
      if (ev.userChoice && typeof ev.userChoice.then === "function") {
        ev.userChoice.then((c) => (!c || c.outcome !== "accepted" ? setDismissed() : hideAll())).catch(() => {});
      }
    } catch (e) {}
  };

  window.addEventListener("beforeinstallprompt", (ev) => {
    ev.preventDefault();
    deferred = ev;
    if (footerWrap) footerWrap.hidden = false;
    if (bar && !isDismissed()) {
      clearReveal();
      timer = window.setTimeout(showBar, 3500);
      window.addEventListener("scroll", onScroll, { passive: true });
    }
  });
  window.addEventListener("appinstalled", () => { deferred = null; hideAll(); });
  window.addEventListener("pagehide", clearReveal);

  if (barInstall) barInstall.addEventListener("click", install);
  if (barDismiss) {
    barDismiss.addEventListener("click", () => { clearReveal(); if (bar) bar.hidden = true; setDismissed(); });
  }

  const ua = navigator.userAgent || "";
  const isIOS = /iPad|iPhone|iPod/.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  const isSafari = /Safari/i.test(ua) && !/CriOS|FxiOS|EdgiOS|OPiOS|DuckDuckGo/i.test(ua);

  if (footerBtn) {
    if (isIOS && isSafari && footerWrap) {
      footerWrap.hidden = false;
      footerBtn.setAttribute("aria-expanded", "false");
    }
    footerBtn.addEventListener("click", () => {
      if (deferred) { install(); return; }
      if (iosTip) {
        const next = !iosTip.hidden;
        iosTip.hidden = next;
        footerBtn.setAttribute("aria-expanded", next ? "false" : "true");
      }
    });
  }
})();
