(() => {
  const raf = typeof window.requestAnimationFrame === "function"
    ? (fn) => window.requestAnimationFrame(fn)
    : (fn) => { fn(); return 0; };

  // 1. Interactive Resume Checklist (/tools/resume/)
  const rcRoot = document.querySelector("[data-resume-checklist]");
  if (rcRoot) {
    const KEY = "vp_resume_checklist_v1";
    const boxes = Array.from(rcRoot.querySelectorAll("[data-rc-id]"));
    const countEl = rcRoot.querySelector("[data-rc-count]");
    const barEl = rcRoot.querySelector("[data-rc-bar]");
    const resetBtn = rcRoot.querySelector("[data-rc-reset]");
    const printBtn = rcRoot.querySelector("[data-rc-print]");
    let state = {};
    try { state = JSON.parse(window.localStorage.getItem(KEY) || "{}"); } catch (e) {}
    const save = () => { try { window.localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} };
    const sync = () => {
      let done = 0;
      boxes.forEach((b) => {
        if (b.checked) done += 1;
        const row = b.closest(".vp-resume-item");
        if (row) row.classList.toggle("is-done", b.checked);
      });
      if (countEl) countEl.textContent = String(done);
      if (barEl) barEl.style.width = `${Math.round((done / Math.max(1, boxes.length)) * 100)}%`;
    };
    boxes.forEach((b) => {
      if (state[b.dataset.rcId]) b.checked = true;
      b.addEventListener("change", () => {
        if (b.checked) state[b.dataset.rcId] = 1;
        else delete state[b.dataset.rcId];
        save();
        sync();
      });
    });
    sync();
    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        boxes.forEach((b) => { b.checked = false; });
        state = {};
        save();
        sync();
      });
    }
    if (printBtn) printBtn.addEventListener("click", () => window.print());
  }

  // 2. Districts Directory Live Search + Region Filter (/districts/)
  const distBar = document.querySelector("[data-district-directory]");
  if (distBar) {
    const searchEl = distBar.querySelector("[data-dist-search]");
    const regionBtns = Array.from(distBar.querySelectorAll("[data-dist-region]"));
    const cards = Array.from(document.querySelectorAll("[data-dist-card]")).map((el) => ({
      el,
      region: el.dataset.region || "all",
      search: (el.dataset.search || "").toLowerCase(),
    }));
    const emptyEl = document.querySelector("[data-dist-empty]");
    let activeRegion = "all";
    let fid = 0;
    const apply = () => {
      fid = 0;
      const q = (searchEl ? searchEl.value : "").trim().toLowerCase();
      let shown = 0;
      for (let i = 0; i < cards.length; i += 1) {
        const c = cards[i];
        const ok = (activeRegion === "all" || c.region === activeRegion) && (!q || c.search.includes(q));
        if (c.el.hidden !== !ok) c.el.hidden = !ok;
        if (ok) shown += 1;
      }
      if (emptyEl) emptyEl.hidden = shown > 0;
    };
    const sched = () => { if (!fid) fid = raf(apply); };
    if (searchEl) {
      searchEl.addEventListener("input", sched);
      searchEl.addEventListener("search", sched);
    }
    regionBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        activeRegion = btn.dataset.distRegion || "all";
        regionBtns.forEach((b) => {
          const on = b === btn;
          b.classList.toggle("is-active", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        });
        sched();
      });
    });
  }

  // 3. RSS Feed Copy Button (/feed/)
  const feedBtn = document.querySelector("[data-copy-feed]");
  if (feedBtn) {
    let tid = 0;
    const label = feedBtn.querySelector("span") || feedBtn;
    const orig = label.textContent || "";
    const flash = () => {
      if (tid) window.clearTimeout(tid);
      label.textContent = feedBtn.getAttribute("data-copied") || "Copied ✓";
      tid = window.setTimeout(() => { label.textContent = orig; tid = 0; }, 2000);
    };
    const fallbackCopy = (text) => {
      const a = document.createElement("textarea");
      a.value = text;
      a.setAttribute("readonly", "");
      a.style.cssText = "position:fixed;opacity:0";
      document.body.appendChild(a);
      a.select();
      try { document.execCommand("copy"); flash(); } catch (e) {}
      a.remove();
    };
    feedBtn.addEventListener("click", () => {
      const url = feedBtn.getAttribute("data-copy-feed") || "";
      if (!url) return;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(flash).catch(() => fallbackCopy(url));
      } else {
        fallbackCopy(url);
      }
    });
  }
})();
