(() => {
  const raf = typeof window.requestAnimationFrame === "function"
    ? (fn) => window.requestAnimationFrame(fn)
    : (fn) => { fn(); return 0; };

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

  let lastChecklistPct = -1;
  function syncChecklistUI() {
    if (!inputs.length) return;
    let done = 0;
    for (let i = 0; i < inputs.length; i += 1) {
      if (inputs[i].checked) done += 1;
    }
    const doneStr = String(done);
    if (countEl && countEl.textContent !== doneStr) countEl.textContent = doneStr;
    const pct = Math.round((done / inputs.length) * 100);
    if (barEl && pct !== lastChecklistPct) {
      lastChecklistPct = pct;
      barEl.style.width = `${pct}%`;
    }
  }

  if (inputs.length) {
    let state = loadChecklist();
    inputs.forEach((el) => {
      if (state[el.dataset.checkId]) el.checked = true;
      el.addEventListener("change", () => {
        if (el.checked) state[el.dataset.checkId] = 1;
        else delete state[el.dataset.checkId];
        saveChecklist(state);
        syncChecklistUI();
      });
    });
    syncChecklistUI();
    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        inputs.forEach((el) => {
          el.checked = false;
        });
        state = {};
        saveChecklist(state);
        syncChecklistUI();
      });
    }
  }

  // 2. Live Emergency Expense Trim Simulator on /layoff/settlement/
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
    const monthNames = isTa ? monthsTa : monthsEn;
    const now = new Date();
    const baseMonth = now.getMonth();
    const baseYear = now.getFullYear();

    const inrFormatter = typeof Intl !== "undefined" ? new Intl.NumberFormat("en-IN") : null;
    const formatInr = (n) => (inrFormatter ? inrFormatter.format(Math.round(n)) : String(Math.round(n)));

    let lastTrim = null;
    let lastTier = "";
    let lastBarPct = -1;
    let sliderRaf = 0;

    function updateRunway() {
      sliderRaf = 0;
      if (!slider || baseExp <= 0) return;
      const trim = Number(slider.value || "0");
      if (trim === lastTrim) return;
      lastTrim = trim;
      const adjExp = Math.max(1, Math.round(baseExp * (1 - trim / 100)));
      const months = Math.round((pool / adjExp) * 10) / 10;
      if (pctOut) pctOut.textContent = `${trim}%`;
      if (monthsOut) monthsOut.textContent = months.toFixed(1);
      if (expOut) expOut.textContent = `₹${formatInr(adjExp)}`;
      const barPct = Math.min(100, Math.round((months / 6) * 100));
      if (bar && barPct !== lastBarPct) {
        lastBarPct = barPct;
        bar.style.width = `${barPct}%`;
      }
      const nextTier = months < 2 ? "lo-runway--critical" : months < 4 ? "lo-runway--caution" : "lo-runway--steady";
      if (nextTier !== lastTier) {
        runwayCard.classList.remove("lo-runway--critical", "lo-runway--caution", "lo-runway--steady");
        runwayCard.classList.add(nextTier);
        lastTier = nextTier;
      }
      if (endOut) {
        const capped = Math.min(Math.floor(months), 120);
        const totalMonths = baseMonth + capped;
        const year = baseYear + Math.floor(totalMonths / 12);
        const mIdx = totalMonths % 12;
        endOut.textContent = `${monthNames[mIdx]} ${year}${months > 120 ? "+" : ""}`;
      }
    }

    if (slider) {
      slider.addEventListener("input", () => {
        if (!sliderRaf) sliderRaf = raf(updateRunway);
      });
    }
  }

  // 3. Instant HR Decoder / News / Tracker search + category filter pills
  const decoderCards = Array.from(document.querySelectorAll("[data-decoder-card]")).map((el) => ({
    el,
    tag: el.dataset.tag || "",
    search: (el.dataset.search || "").toLowerCase(),
  }));
  const decoderSearch = document.querySelector("[data-decoder-search]");
  const decoderEmpty = document.querySelector("[data-decoder-empty]");
  const filterBtns = Array.from(document.querySelectorAll("[data-decoder-filter]"));
  let activeTag = "all";
  let filterRaf = 0;

  function applyDecoderFilter() {
    filterRaf = 0;
    if (!decoderCards.length) return;
    const q = (decoderSearch ? decoderSearch.value : "").trim().toLowerCase();
    let visible = 0;
    for (let i = 0; i < decoderCards.length; i += 1) {
      const item = decoderCards[i];
      const tagOk = activeTag === "all" || item.tag === activeTag;
      const textOk = !q || item.search.includes(q);
      const hide = !(tagOk && textOk);
      if (item.el.hidden !== hide) item.el.hidden = hide;
      if (!hide) visible += 1;
    }
    if (decoderEmpty && decoderEmpty.hidden !== (visible > 0)) {
      decoderEmpty.hidden = visible > 0;
    }
  }

  function scheduleDecoderFilter() {
    if (!filterRaf) filterRaf = raf(applyDecoderFilter);
  }

  if (decoderSearch) decoderSearch.addEventListener("input", scheduleDecoderFilter);
  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeTag = btn.dataset.decoderFilter || "all";
      filterBtns.forEach((b) => {
        const active = b === btn;
        b.classList.toggle("is-active", active);
        b.setAttribute("aria-pressed", active ? "true" : "false");
      });
      scheduleDecoderFilter();
    });
  });

  // 4. Delegated click actions: print, scam samples, copy scripts, story replies
  const scamInput = document.querySelector("#scam-input");
  const storyParent = document.querySelector("#story-comment-form #id_parent");
  const storyBody = document.querySelector("#story-comment-form #id_body");
  const storyReplying = document.querySelector("#story-replying");
  const storyReplyingLabel = document.querySelector("#story-replying-label");
  const storyCancel = document.querySelector("#story-reply-cancel");
  const copyTimers = typeof WeakMap !== "undefined" ? new WeakMap() : null;

  if (storyCancel && storyParent && storyReplying) {
    storyCancel.addEventListener("click", () => {
      storyParent.value = "";
      storyReplying.hidden = true;
    });
  }

  const hasDelegated = Boolean(
    document.querySelector("[data-print-sheet], [data-fill-sample], [data-copy-script], [data-story-reply]")
  );

  if (hasDelegated) {
    document.addEventListener("click", (event) => {
      const target = event.target instanceof Element ? event.target : null;
      if (!target) return;
      const printBtn = target.closest("[data-print-sheet]");
      if (printBtn) {
        window.print();
        return;
      }

      if (scamInput) {
        const sampleBtn = target.closest("[data-fill-sample]");
        if (sampleBtn) {
          scamInput.value = sampleBtn.getAttribute("data-fill-sample") || "";
          scamInput.focus();
          return;
        }
      }

      const copyBtn = target.closest("[data-copy-script]");
      if (copyBtn) {
        const raw = copyBtn.getAttribute("data-copy-script") || "";
        const targetEl = raw && !/\s/.test(raw) ? document.getElementById(raw) : null;
        const text = targetEl ? (targetEl.textContent || "").trim() : raw;
        if (!text) return;
        const done = copyBtn.getAttribute("data-copied") || "Copied ✓";
        const label = copyBtn.querySelector("span") || copyBtn;
        if (label.dataset.origLabel === undefined) {
          label.dataset.origLabel = label.textContent || "";
        }
        const orig = label.dataset.origLabel;
        const mark = () => {
          if (copyTimers && copyTimers.has(label)) {
            window.clearTimeout(copyTimers.get(label));
          }
          label.textContent = done;
          const tid = window.setTimeout(() => {
            label.textContent = orig;
            if (copyTimers) copyTimers.delete(label);
          }, 2000);
          if (copyTimers) copyTimers.set(label, tid);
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
        return;
      }

      if (storyParent && storyBody && storyReplying) {
        const replyBtn = target.closest("[data-story-reply]");
        if (replyBtn) {
          storyParent.value = replyBtn.dataset.storyReply || "";
          const who = replyBtn.dataset.name || "";
          if (storyReplyingLabel) {
            storyReplyingLabel.textContent = document.documentElement.lang === "ta"
              ? `${who} கருத்திற்குப் பதில்`
              : `Replying to ${who}`;
          }
          storyReplying.hidden = false;
          storyBody.focus();
        }
      }
    });
  }
})();
