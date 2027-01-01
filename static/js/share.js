(() => {
  const webBtns = document.querySelectorAll("[data-web-share]");
  if (!navigator.share) webBtns.forEach((b) => { b.hidden = true; });
  if (!webBtns.length && !document.querySelector("[data-share-copy]") && !document.querySelector("[data-copy-summary]")) return;

  const timers = typeof WeakMap !== "undefined" ? new WeakMap() : null;
  const flash = (el, done) => {
    if (el.dataset.origLabel === undefined) el.dataset.origLabel = el.textContent || "";
    const orig = el.dataset.origLabel;
    if (timers && timers.has(el)) window.clearTimeout(timers.get(el));
    el.textContent = done;
    const tid = window.setTimeout(() => { el.textContent = orig; if (timers) timers.delete(el); }, 2000);
    if (timers) timers.set(el, tid);
  };
  const copy = (text, el, done) => {
    const ok = () => flash(el, done);
    const fb = () => {
      const a = document.createElement("textarea");
      a.value = text;
      a.setAttribute("readonly", "");
      a.style.cssText = "position:fixed;opacity:0";
      document.body.appendChild(a);
      a.select();
      try { document.execCommand("copy"); ok(); } catch (e) {}
      a.remove();
    };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(ok).catch(fb);
    else fb();
  };
  const txt = (n) => (n?.textContent || "").replace(/\s+/g, " ").trim();

  document.addEventListener("click", (e) => {
    const t = e.target instanceof Element ? e.target : null;
    if (!t) return;
    const s = t.closest("[data-copy-summary]");
    if (s) {
      const src = (s.closest("[data-summary-root]") || document).querySelector("[data-summary-source]");
      const rows = src ? [...src.querySelectorAll(".lo-big-number,.verified,.meta-line,dl>div")].map((n) => (n.tagName === "DIV" ? `${txt(n.querySelector("dt"))}: ${txt(n.querySelector("dd"))}` : txt(n))).filter(Boolean) : [];
      return copy([s.getAttribute("data-summary-title") || document.title, ...rows, location.href].join("\n"), s.querySelector("span") || s, s.getAttribute("data-copied") || "Copied ✓");
    }
    const c = t.closest("[data-share-copy]");
    if (c) return copy(c.getAttribute("data-share-copy") || "", c, c.getAttribute("data-copied") || "Copied");
    const w = t.closest("[data-web-share]");
    if (w && navigator.share) navigator.share({ title: w.getAttribute("data-share-title") || "வேலைPechu", text: w.getAttribute("data-share-text") || "", url: w.getAttribute("data-share-url") || location.href }).catch(() => {});
  });
})();
