(() => {
  const root = document.querySelector("[data-dm-thread]");
  const log = root && root.querySelector("[data-dm-log]");
  if (!root || !log) return;

  const pollUrl = root.getAttribute("data-poll-url") || "";
  if (!pollUrl) return;

  let lastId = Number(root.getAttribute("data-last-id") || "0") || 0;
  let timer = 0;
  let ctrl = null;
  let stopped = false;

  const buildNode = (m) => {
    const wrap = document.createElement("div");
    wrap.className = "vp-dm-bubble" + (m.mine ? " is-mine" : "");
    wrap.setAttribute("data-msg-id", String(m.id));
    const meta = document.createElement("p");
    meta.className = "vp-dm-bubble-meta";
    const strong = document.createElement("strong");
    strong.textContent = m.sender_name || "";
    const time = document.createElement("span");
    time.textContent = m.created_at || "";
    meta.append(strong, " · ", time);
    const body = document.createElement("div");
    body.className = "vp-dm-bubble-body";
    const p = document.createElement("p");
    p.textContent = m.body || "";
    body.append(p);
    wrap.append(meta, body);
    return wrap;
  };

  const schedule = (ms) => {
    if (stopped || document.hidden) return;
    if (timer) window.clearTimeout(timer);
    timer = window.setTimeout(poll, ms);
  };

  const poll = () => {
    if (stopped || document.hidden || !navigator.onLine) return;
    if (ctrl) ctrl.abort();
    ctrl = typeof AbortController === "function" ? new AbortController() : null;
    fetch(`${pollUrl}?after=${lastId}`, {
      headers: { Accept: "application/json" },
      credentials: "same-origin",
      signal: ctrl ? ctrl.signal : undefined,
    })
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        if (!data || !data.ok) {
          schedule(12000);
          return;
        }
        if (data.status && data.status !== "accepted") {
          stopped = true;
          return;
        }
        const msgs = data.messages || [];
        if (msgs.length) {
          const frag = document.createDocumentFragment();
          msgs.forEach((m) => {
            if (m.id > lastId) lastId = m.id;
            if (!log.querySelector(`[data-msg-id="${m.id}"]`)) {
              frag.append(buildNode(m));
            }
          });
          log.append(frag);
        }
        schedule(6000);
      })
      .catch(() => schedule(12000));
  };

  document.addEventListener("visibilitychange", () => {
    if (!document.hidden && !stopped) poll();
  });
  window.addEventListener("pagehide", () => {
    if (timer) { window.clearTimeout(timer); timer = 0; }
    if (ctrl) { ctrl.abort(); ctrl = null; }
  });
  window.addEventListener("pageshow", (ev) => {
    if (ev.persisted && !stopped) poll();
  });

  schedule(6000);
})();
