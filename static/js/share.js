(() => {
  const webShareBtns = document.querySelectorAll("[data-web-share]");
  if (!navigator.share) {
    webShareBtns.forEach((btn) => {
      btn.hidden = true;
    });
  }

  const hasControls = Boolean(webShareBtns.length || document.querySelector("[data-share-copy]"));
  if (!hasControls) return;

  const timers = typeof WeakMap !== "undefined" ? new WeakMap() : null;

  document.addEventListener("click", (event) => {
    const target = event.target instanceof Element ? event.target : null;
    if (!target) return;
    const copyBtn = target.closest("[data-share-copy]");
    if (copyBtn) {
      const text = copyBtn.getAttribute("data-share-copy") || "";
      const done = copyBtn.getAttribute("data-copied") || "Copied";
      if (copyBtn.dataset.origLabel === undefined) {
        copyBtn.dataset.origLabel = copyBtn.textContent || "";
      }
      const restore = copyBtn.dataset.origLabel;
      const ok = () => {
        if (timers && timers.has(copyBtn)) {
          window.clearTimeout(timers.get(copyBtn));
        }
        copyBtn.textContent = done;
        const tid = window.setTimeout(() => {
          copyBtn.textContent = restore;
          if (timers) timers.delete(copyBtn);
        }, 2000);
        if (timers) timers.set(copyBtn, tid);
      };
      const fallbackCopy = () => {
        const area = document.createElement("textarea");
        area.value = text;
        area.setAttribute("readonly", "");
        area.style.position = "fixed";
        area.style.opacity = "0";
        document.body.appendChild(area);
        area.select();
        try {
          document.execCommand("copy");
          ok();
        } catch (err) {
          /* ignore */
        }
        area.remove();
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(ok).catch(fallbackCopy);
        return;
      }
      fallbackCopy();
      return;
    }

    const shareBtn = target.closest("[data-web-share]");
    if (shareBtn && navigator.share) {
      navigator
        .share({
          title: shareBtn.getAttribute("data-share-title") || "வேலைPechu",
          text: shareBtn.getAttribute("data-share-text") || "",
          url: shareBtn.getAttribute("data-share-url") || window.location.href,
        })
        .catch(() => {});
    }
  });
})();
