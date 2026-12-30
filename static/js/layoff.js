(() => {
  // 1. 48-Hour Checklist with private localStorage persistence + progress bar
  const STORAGE_KEY = "vp_layoff_checklist_v1";
  const inputs = Array.from(document.querySelectorAll("[data-check-id]"));
  const countEl = document.querySelector("[data-checklist-count]");
  const barEl = document.querySelector("[data-checklist-bar]");
  const resetBtn = document.querySelector("[data-checklist-reset]");

  function loadChecklist() {
    try {
      return JSON.parse(window.localStorage.getItem(STORAGE_KEY) || "{}");
    } catch (err) {
      return {};
    }
  }

  function saveChecklist(state) {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (err) {
      /* private browsing fallback */
    }
  }

  function syncChecklistUI() {
    if (!inputs.length) return;
    const done = inputs.filter((el) => el.checked).length;
    if (countEl) countEl.textContent = String(done);
    if (barEl) barEl.style.width = `${Math.round((done / inputs.length) * 100)}%`;
  }

  if (inputs.length) {
    const saved = loadChecklist();
    inputs.forEach((el) => {
      if (saved[el.dataset.checkId]) el.checked = true;
      el.addEventListener("change", () => {
        const next = loadChecklist();
        if (el.checked) next[el.dataset.checkId] = 1;
        else delete next[el.dataset.checkId];
        saveChecklist(next);
        syncChecklistUI();
      });
    });
    syncChecklistUI();
    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        inputs.forEach((el) => {
          el.checked = false;
        });
        saveChecklist({});
        syncChecklistUI();
      });
    }
  }

  // 2. One-click 1-Page PDF / Print trigger
  document.querySelectorAll("[data-print-sheet]").forEach((btn) => {
    btn.addEventListener("click", () => window.print());
  });

  // 3. Live Emergency Expense Trim Simulator on /layoff/settlement/
  const runwayCard = document.querySelector("[data-runway-card]");
  if (runwayCard) {
    const slider = runwayCard.querySelector("[data-trim-slider]");
    const pctOut = runwayCard.querySelector("[data-trim-pct]");
    const monthsOut = runwayCard.querySelector("[data-runway-months]");
    const endOut = runwayCard.querySelector("[data-runway-end]");
    const expOut = runwayCard.querySelector("[data-runway-exp]");
    const bar = runwayCard.querySelector("[data-runway-bar]");
    const pool = Number(runwayCard.dataset.pool || "0");
    const baseExp = Number(runwayCard.dataset.expenses || "0");
    const isTa = runwayCard.dataset.lang === "ta";
    const monthsEn = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    const monthsTa = ["ஜன", "பிப்", "மார்", "ஏப்", "மே", "ஜூன்", "ஜூலை", "ஆக", "செப்", "அக்", "நவ", "டிச"];

    const inrFormatter = typeof Intl !== "undefined" ? new Intl.NumberFormat("en-IN") : null;
    const formatInr = (n) => (inrFormatter ? inrFormatter.format(Math.round(n)) : String(Math.round(n)));

    function updateRunway() {
      if (!slider || baseExp <= 0) return;
      const trim = Number(slider.value || "0");
      const adjExp = Math.max(1, Math.round(baseExp * (1 - trim / 100)));
      const months = Math.round((pool / adjExp) * 10) / 10;
      if (pctOut) pctOut.textContent = `${trim}%`;
      if (monthsOut) monthsOut.textContent = months.toFixed(1);
      if (expOut) expOut.textContent = `₹${formatInr(adjExp)}`;
      if (bar) bar.style.width = `${Math.min(100, Math.round((months / 6) * 100))}%`;
      runwayCard.classList.remove("lo-runway--critical", "lo-runway--caution", "lo-runway--steady");
      runwayCard.classList.add(months < 2 ? "lo-runway--critical" : months < 4 ? "lo-runway--caution" : "lo-runway--steady");
      if (endOut) {
        const now = new Date();
        const capped = Math.min(Math.floor(months), 120);
        const totalMonths = now.getMonth() + capped;
        const year = now.getFullYear() + Math.floor(totalMonths / 12);
        const mIdx = totalMonths % 12;
        const names = isTa ? monthsTa : monthsEn;
        endOut.textContent = `${names[mIdx]} ${year}${months > 120 ? "+" : ""}`;
      }
    }

    if (slider) slider.addEventListener("input", updateRunway);
  }

  // 4. Sample scam text fillers on /layoff/scam-check/
  const scamInput = document.querySelector("#scam-input");
  if (scamInput) {
    document.querySelectorAll("[data-fill-sample]").forEach((btn) => {
      btn.addEventListener("click", () => {
        scamInput.value = btn.getAttribute("data-fill-sample") || "";
        scamInput.focus();
      });
    });
  }

  // 5. Instant HR Decoder search + category filter pills
  const decoderCards = Array.from(document.querySelectorAll("[data-decoder-card]")).map((el) => ({
    el,
    tag: el.dataset.tag || "",
    search: el.dataset.search || "",
  }));
  const decoderSearch = document.querySelector("[data-decoder-search]");
  const decoderEmpty = document.querySelector("[data-decoder-empty]");
  const filterBtns = Array.from(document.querySelectorAll("[data-decoder-filter]"));
  let activeTag = "all";

  function applyDecoderFilter() {
    if (!decoderCards.length) return;
    const q = (decoderSearch ? decoderSearch.value : "").trim().toLowerCase();
    let visible = 0;
    decoderCards.forEach((item) => {
      const tagOk = activeTag === "all" || item.tag === activeTag;
      const textOk = !q || item.search.includes(q);
      const hide = !(tagOk && textOk);
      if (item.el.hidden !== hide) item.el.hidden = hide;
      if (!hide) visible += 1;
    });
    if (decoderEmpty && decoderEmpty.hidden !== (visible > 0)) {
      decoderEmpty.hidden = visible > 0;
    }
  }

  if (decoderSearch) decoderSearch.addEventListener("input", applyDecoderFilter);
  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeTag = btn.dataset.decoderFilter || "all";
      filterBtns.forEach((b) => {
        const active = b === btn;
        b.classList.toggle("is-active", active);
        b.setAttribute("aria-pressed", active ? "true" : "false");
      });
      applyDecoderFilter();
    });
  });

  // 6. One-click copy scripts on /layoff/decoder/ and /layoff/notice-buyout/
  document.querySelectorAll("[data-copy-script]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const raw = btn.getAttribute("data-copy-script") || "";
      const targetEl = raw && !/\s/.test(raw) ? document.getElementById(raw) : null;
      const text = targetEl ? (targetEl.textContent || "").trim() : raw;
      if (!text) return;
      const done = btn.getAttribute("data-copied") || "Copied ✓";
      const label = btn.querySelector("span") || btn;
      const prev = label.textContent;
      const mark = () => {
        label.textContent = done;
        window.setTimeout(() => {
          label.textContent = prev;
        }, 2000);
      };
      const fallbackCopy = () => {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        try {
          document.execCommand("copy");
          mark();
        } catch (err) {
          /* ignore */
        }
        ta.remove();
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(mark).catch(fallbackCopy);
        return;
      }
      fallbackCopy();
    });
  });

  // 7. Reply-to-comment wiring on /layoff/stories/<slug>/
  const storyParent = document.querySelector("#story-comment-form #id_parent");
  const storyBody = document.querySelector("#story-comment-form #id_body");
  const storyReplying = document.querySelector("#story-replying");
  const storyReplyingLabel = document.querySelector("#story-replying-label");
  const storyCancel = document.querySelector("#story-reply-cancel");
  if (storyParent && storyBody && storyReplying) {
    document.querySelectorAll("[data-story-reply]").forEach((btn) => {
      btn.addEventListener("click", () => {
        storyParent.value = btn.dataset.storyReply || "";
        const who = btn.dataset.name || "";
        if (storyReplyingLabel) {
          storyReplyingLabel.textContent = document.documentElement.lang === "ta"
            ? `${who} கருத்திற்குப் பதில்`
            : `Replying to ${who}`;
        }
        storyReplying.hidden = false;
        storyBody.focus();
      });
    });
    if (storyCancel) {
      storyCancel.addEventListener("click", () => {
        storyParent.value = "";
        storyReplying.hidden = true;
      });
    }
  }
})();
