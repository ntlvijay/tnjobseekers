(() => {
  const form = document.querySelector("[data-live-calc]");
  if (!form) return;
  const mode = form.dataset.liveCalc;
  const out = form.querySelector("[data-live-preview]");
  if (!out) return;
  const raf = typeof window.requestAnimationFrame === "function" ? (f) => window.requestAnimationFrame(f) : (f) => { f(); return 0; };
  const isTa = document.documentElement.lang === "ta";
  const fmt = typeof Intl !== "undefined" ? new Intl.NumberFormat("en-IN") : null;
  const inr = (n) => `₹${fmt ? fmt.format(Math.round(n)) : Math.round(n)}`;
  // Returns null if empty, a finite number if valid, or NaN if non-empty invalid text.
  const parseNum = (name) => {
    const el = form.querySelector(`[name="${name}"]`);
    if (!el) return null;
    const s = String(el.value || "").replace(/[₹,\s]/g, "");
    if (!s) return null;
    const v = Number(s);
    return Number.isFinite(v) ? v : NaN;
  };
  const optNum = (name, fb) => {
    const v = parseNum(name);
    return v === null ? fb : v;
  };
  const inRange = (v, min, max) => Number.isFinite(v) && v >= min && v <= max;
  const chk = (name) => Boolean(form.querySelector(`[name="${name}"]`)?.checked);
  const str = (name, fb = "") => (form.querySelector(`[name="${name}"]`)?.value || fb);
  const hide = () => { out.hidden = true; };
  let rid = 0;

  const render = () => {
    rid = 0;
    let label = "", mainVal = "", sub = "";
    if (mode === "ctc") {
      let annual = parseNum("ctc");
      const fRaw = parseNum("fixed"), vRaw = parseNum("variable"), pfPct = optNum("pf", 12);
      if ((fRaw !== null && !Number.isFinite(fRaw)) || (vRaw !== null && !Number.isFinite(vRaw))) return hide();
      if (annual === null && (fRaw !== null || vRaw !== null)) annual = (fRaw || 0) + (vRaw || 0);
      if (!inRange(annual, 1, 1e8) || !inRange(pfPct, 0, 40)) return hide();
      let fixed = annual, variable = 0;
      if (fRaw !== null && vRaw === null) {
        if (!inRange(fRaw, 0, annual)) return hide();
        fixed = fRaw; variable = annual - fRaw;
      } else if (vRaw !== null && fRaw === null) {
        if (!inRange(vRaw, 0, annual)) return hide();
        variable = vRaw; fixed = annual - vRaw;
      } else if (fRaw !== null && vRaw !== null) {
        if (!inRange(fRaw, 0, annual) || !inRange(vRaw, 0, annual) || Math.abs(fRaw + vRaw - annual) > 1) return hide();
        fixed = fRaw; variable = annual - fRaw;
      }
      const moFixed = Math.round((fixed / 12) * 100) / 100;
      const basic = Math.min(moFixed * 0.5, 25000);
      const empPf = Math.round((basic * pfPct) / 100);
      const moIn = Math.round(moFixed - empPf);
      const yrIn = moIn * 12;
      label = isTa ? "உடனடி மாதக் கைச் சம்பளம்" : "Live monthly in-hand preview";
      mainVal = `${inr(moIn)}${isTa ? "/மாதம்" : "/mo"}`;
      sub = annual < 1e5
        ? (isTa ? "குறிப்பு: இது மாத சம்பளம் போல் உள்ளது — 12 ஆல் பெருக்கி உள்ளிடவும்" : "Heads up: looks like monthly pay — multiply by 12 for annual CTC")
        : (isTa ? `PF ${inr(empPf)}/மாதம் · ஆண்டு கைச் சம்பளம் ${inr(yrIn)}${variable > 0 ? ` · போனஸ் ${inr(variable)}` : ""}` : `PF ${inr(empPf)}/mo · Annual fixed ${inr(yrIn)}${variable > 0 ? ` · Bonus ${inr(variable)}` : ""}`);
    } else if (mode === "settlement") {
      const gross = parseNum("gross"), basicRaw = parseNum("basic");
      const years = optNum("years", 0), notice = optNum("notice", 0), leave = optNum("leave", 0);
      if (!inRange(gross, 1, 1e7) || !inRange(years, 0, 50) || !inRange(notice, 0, 180) || !inRange(leave, 0, 300)) return hide();
      if (basicRaw !== null && (!Number.isFinite(basicRaw) || basicRaw <= 0 || basicRaw > gross)) return hide();
      const basic = basicRaw !== null ? basicRaw : Math.round(gross * 0.5);
      const nPay = Math.round((gross / 30) * notice);
      const lPay = Math.round((basic / 30) * leave);
      const elig = chk("fixed_term") ? years >= 1 : years >= 4.6;
      const gYrs = elig ? (years - Math.floor(years) > 0.5 ? Math.floor(years) + 1 : Math.floor(years)) : 0;
      const grat = elig ? Math.min(2e6, Math.round((15 / 26) * basic * gYrs)) : 0;
      label = isTa ? "உடனடி தோராய செட்டில்மென்ட்" : "Live settlement preview";
      mainVal = inr(nPay + lPay + grat);
      sub = isTa ? `நோட்டீஸ் ${inr(nPay)} · விடுப்பு ${inr(lPay)} · கிராஜுவிட்டி ${inr(grat)}` : `Notice ${inr(nPay)} · Leave ${inr(lPay)} · Gratuity ${inr(grat)}`;
    } else if (mode === "pf") {
      const bal = parseNum("pf_balance"), yrs = optNum("service_years", 0), mos = optNum("service_months", 0);
      if (!inRange(bal, 1, 1e8) || !inRange(yrs, 0, 45) || !inRange(mos, 0, 11)) return hide();
      const unemp = Number(str("unemployed_months", "1"));
      if (!Number.isFinite(unemp) || unemp < 0) return hide();
      const pan = chk("pan_linked"), f15g = chk("form_15g");
      const grossW = unemp === 0 ? 0 : unemp >= 12 ? Math.round(bal) : Math.round(bal * 0.75);
      const rate = grossW > 50000 && Math.floor(yrs * 12 + mos) < 60 ? (pan ? (f15g ? 0 : 10) : 20) : 0;
      const tds = Math.round((grossW * rate) / 100);
      label = isTa ? "உடனடி PF கைத் தொகை" : "Live PF in-hand preview";
      mainVal = inr(Math.max(0, grossW - tds));
      sub = unemp === 0 ? (isTa ? "1 மாதம் கழித்து 75% முன்பணம் எடுக்கலாம்" : "Wait 1 month for 75% Form 31 advance") : (isTa ? `எடுப்பு ${inr(grossW)} · TDS (${rate}%) ${inr(tds)}` : `Eligible ${inr(grossW)} · TDS (${rate}%) ${inr(tds)}`);
    } else if (mode === "buyout") {
      const gross = parseNum("gross"), basicRaw = parseNum("basic");
      const cDays = optNum("contract_days", 90), sDays = optNum("served_days", 0);
      if (!inRange(gross, 1, 1e7) || !inRange(cDays, 1, 180) || !inRange(sDays, 0, cDays)) return hide();
      if (basicRaw !== null && (!Number.isFinite(basicRaw) || basicRaw <= 0 || basicRaw > gross)) return hide();
      const basic = basicRaw !== null ? basicRaw : Math.round(gross * 0.5);
      const div = Number(str("divisor", "30")) === 26 ? 26 : 30, sf = Math.round(cDays - sDays);
      const bCost = Math.round((basic / div) * sf), gCost = Math.round((gross / div) * sf);
      label = isTa ? `உடனடி பைஅவுட் (${sf} நாட்கள்)` : `Live buyout preview (${sf} days)`;
      mainVal = inr(str("calc_basis", "basic") === "gross" ? gCost : bCost);
      sub = `Basic: ${inr(bCost)} · Gross: ${inr(gCost)} · 0% GST`;
    } else {
      return hide();
    }
    out.replaceChildren();
    const left = document.createElement("div");
    const tSpan = document.createElement("span");
    tSpan.textContent = `${label}: `;
    const st = document.createElement("strong");
    st.textContent = mainVal;
    left.append(tSpan, st);
    const right = document.createElement("span");
    right.textContent = sub;
    out.append(left, right);
    out.hidden = false;
  };

  const sched = () => { if (!rid) rid = raf(render); };
  form.addEventListener("input", sched);
  form.addEventListener("change", sched);
  form.addEventListener("click", (e) => {
    const btn = e.target instanceof Element ? e.target.closest("[data-preset]") : null;
    if (!btn) return;
    try {
      const vals = JSON.parse(btn.getAttribute("data-preset") || "{}");
      Object.entries(vals).forEach(([k, v]) => {
        const el = form.querySelector(`[name="${k}"]`);
        if (!el) return;
        if (el.type === "checkbox") el.checked = Boolean(v);
        else el.value = String(v);
      });
      render();
    } catch (err) { /* ignore malformed preset */ }
  });
})();
