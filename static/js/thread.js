(() => {
  const board = document.querySelector("#thread-board");
  if (!board) return;

  const log = board.querySelector("#thread-log");
  const form = board.querySelector("#thread-form");
  const typingEl = board.querySelector("#thread-typing");
  const emptyEl = () => log.querySelector(".thread-empty");
  const parentInput = form && form.querySelector("#id_parent");
  const bodyInput = form && form.querySelector("#id_body");
  const replying = board.querySelector("#thread-replying");
  const replyingLabel = board.querySelector("#thread-replying-label");
  const lang = board.dataset.lang === "ta" ? "ta" : "en";
  const canReply = board.dataset.canReply === "1";
  const POLL_MIN = 8000;
  const POLL_MAX = 15000;
  let pollDelay = POLL_MIN;
  let pollEtag = "";
  let pollTimer;
  let pollInFlight = false;
  let pollController = null;
  let timeInterval = 0;
  let resizeRaf = 0;
  const copy = lang === "ta"
    ? {
        replyTo: (name) => `${name} அவர்களுக்குப் பதில்`,
        typingOne: (name) => `${name} எழுதிக்கொண்டிருக்கிறார்கள்…`,
        typingMany: (names) => `${names} எழுதிக்கொண்டிருக்கிறார்கள்…`,
        sendFail: "பதிலை அனுப்ப முடியவில்லை.",
        deleteFail: "பதிலை நீக்க முடியவில்லை.",
        rateLimit: "பல முறை முயன்றீர்கள். ஒரு நிமிடம் கழித்து மீண்டும் முயல்க.",
        confirmDelete: "இந்தப் பதிலை நீக்கவா?",
        reply: "இதற்குப் பதில்",
        remove: "நீக்குக",
        report: "புகார்",
        justNow: "இப்போது",
        minute: "1 நிமிடத்திற்கு முன்",
        minutes: (n) => `${n} நிமிடங்களுக்கு முன்`,
        hour: "1 மணி நேரத்திற்கு முன்",
        hours: (n) => `${n} மணி நேரத்திற்கு முன்`,
        yesterday: "நேற்று",
        days: (n) => `${n} நாட்களுக்கு முன்`,
      }
    : {
        replyTo: (name) => `Replying to ${name}`,
        typingOne: (name) => `${name} is typing…`,
        typingMany: (names) => `${names} are typing…`,
        sendFail: "Could not send that reply.",
        deleteFail: "Could not delete that reply.",
        rateLimit: "Too many attempts. Wait a minute and try again.",
        confirmDelete: "Delete this reply?",
        reply: "Reply",
        remove: "Delete",
        report: "Report",
        justNow: "Just now",
        minute: "1 minute ago",
        minutes: (n) => `${n} minutes ago`,
        hour: "1 hour ago",
        hours: (n) => `${n} hours ago`,
        yesterday: "Yesterday",
        days: (n) => `${n} days ago`,
      };

  function csrfToken() {
    const field = board.querySelector("[name=csrfmiddlewaretoken]");
    if (field && field.value) return field.value;
    const match = document.cookie.match(/csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : "";
  }

  function relativeLabel(iso, nowMs) {
    const ms = typeof iso === "number" ? iso : Date.parse(iso);
    if (Number.isNaN(ms)) return "";
    const seconds = Math.max(0, Math.round(((nowMs || Date.now()) - ms) / 1000));
    if (seconds < 45) return copy.justNow;
    if (seconds < 90) return copy.minute;
    if (seconds < 3600) return copy.minutes(Math.floor(seconds / 60));
    if (seconds < 5400) return copy.hour;
    if (seconds < 86400) return copy.hours(Math.floor(seconds / 3600));
    if (seconds < 172800) return copy.yesterday;
    if (seconds < 2592000) return copy.days(Math.floor(seconds / 86400));
    return new Date(ms).toLocaleDateString(lang === "ta" ? "ta-IN" : "en-IN", { day: "2-digit", month: "short", year: "numeric" });
  }

  function refreshTimes() {
    if (document.hidden) return;
    const now = Date.now();
    log.querySelectorAll("time[data-created]").forEach((el) => {
      const iso = el.dataset.created;
      if (el._tsIso !== iso) {
        el._tsIso = iso;
        el._tsMs = Date.parse(iso);
      }
      const next = Number.isNaN(el._tsMs) ? "" : relativeLabel(el._tsMs, now);
      if (el.textContent !== next) el.textContent = next;
    });
  }

  function setBody(target, text) {
    const str = String(text || "");
    if (target.dataset.body === str) return;
    target.dataset.body = str;
    const frag = document.createDocumentFragment();
    const lines = str.split("\n");
    for (let i = 0; i < lines.length; i += 1) {
      if (i) frag.append(document.createElement("br"));
      frag.append(document.createTextNode(lines[i]));
    }
    target.replaceChildren(frag);
  }

  function reactUrl(id) {
    return `${board.dataset.reactBase}${id}/react/`;
  }

  function reactionsSig(reactions) {
    return (reactions || []).map((r) => `${r.emoji}:${r.count || 0}:${r.mine ? 1 : 0}`).join("|");
  }

  function renderReactions(wrap, node) {
    const sig = reactionsSig(node.reactions);
    if (wrap.dataset.sig === sig) return;
    wrap.dataset.sig = sig;
    const frag = document.createDocumentFragment();
    (node.reactions || []).forEach((reaction) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "thread-react" + (reaction.mine ? " is-on" : "");
      btn.setAttribute("aria-pressed", reaction.mine ? "true" : "false");
      btn.dataset.emoji = reaction.emoji;
      btn.dataset.comment = String(node.id);
      if (!canReply) btn.disabled = true;
      const emoji = document.createElement("span");
      emoji.textContent = reaction.emoji;
      const count = document.createElement("span");
      count.className = "thread-react-count";
      count.textContent = reaction.count || "";
      count.hidden = !reaction.count;
      btn.append(emoji, count);
      frag.append(btn);
    });
    wrap.replaceChildren(frag);
  }

  function renderMessage(node, nested) {
    const article = document.createElement("article");
    article.className = "thread-msg" + (node.mine ? " is-mine" : "") + (nested ? " is-reply" : "");
    article.dataset.commentId = String(node.id);
    article.id = "comment-" + node.id;

    const avatar = document.createElement("span");
    avatar.className = "thread-avatar";
    avatar.setAttribute("aria-hidden", "true");
    avatar.style.background = node.avatar || "#0f766e";
    avatar.textContent = node.initials || "?";

    const col = document.createElement("div");
    col.className = "thread-col";

    const meta = document.createElement("p");
    meta.className = "thread-meta";
    const name = document.createElement("strong");
    name.textContent = node.author_name || "";
    const time = document.createElement("time");
    time.dateTime = node.created_iso || "";
    time.dataset.created = node.created_iso || "";
    time.textContent = node.created_label || relativeLabel(node.created_iso);
    meta.append(name, time);

    const bubble = document.createElement("div");
    bubble.className = "thread-bubble";
    setBody(bubble, node.body);

    const actions = document.createElement("div");
    actions.className = "thread-actions";
    const reacts = document.createElement("div");
    reacts.className = "thread-reacts";
    renderReactions(reacts, node);
    actions.append(reacts);

    if (canReply) {
      const reply = document.createElement("button");
      reply.type = "button";
      reply.className = "thread-reply-btn";
      reply.dataset.parent = String(node.id);
      reply.dataset.name = node.author_name || "";
      reply.textContent = copy.reply;
      actions.append(reply);
    }
    if (node.delete_url) {
      const del = document.createElement("a");
      del.className = "thread-delete";
      del.href = node.delete_url;
      del.dataset.delete = String(node.id);
      del.textContent = copy.remove;
      actions.append(del);
    } else if (node.report_url) {
      const report = document.createElement("a");
      report.className = "thread-report";
      report.href = node.report_url;
      report.textContent = copy.report;
      actions.append(report);
    }

    col.append(meta, bubble, actions);
    if (!nested) {
      const nest = document.createElement("div");
      nest.className = "thread-replies";
      (node.replies || []).forEach((reply) => nest.append(renderMessage(reply, true)));
      col.append(nest);
    }

    article.append(avatar, col);
    return article;
  }

  function nearBottom() {
    return log.scrollHeight - log.scrollTop - log.clientHeight < 80;
  }

  function upsert(node, nested, byId) {
    const idKey = String(node.id);
    const existing = byId ? byId.get(idKey) : log.querySelector(`[data-comment-id="${idKey}"]`);
    if (existing) {
      const reacts = existing.querySelector(":scope > .thread-col > .thread-actions > .thread-reacts");
      if (reacts) renderReactions(reacts, node);
      const bubble = existing.querySelector(":scope > .thread-col > .thread-bubble");
      if (bubble && node.body != null) setBody(bubble, node.body);
      const name = existing.querySelector(":scope > .thread-col > .thread-meta > strong");
      if (name && node.author_name && name.textContent !== node.author_name) {
        name.textContent = node.author_name;
      }
      const time = existing.querySelector("time[data-created]");
      if (time && node.created_iso) {
        if (time.dataset.created !== node.created_iso) {
          time.dataset.created = node.created_iso;
          time._tsIso = undefined;
        }
        const label = node.created_label || relativeLabel(node.created_iso);
        if (time.textContent !== label) time.textContent = label;
      }
      (node.replies || []).forEach((reply) => upsert(reply, true, byId));
      return existing;
    }
    const el = renderMessage(node, nested);
    if (node.parent_id) {
      const parentKey = String(node.parent_id);
      const parent = byId ? byId.get(parentKey) : log.querySelector(`[data-comment-id="${parentKey}"]`);
      const nest = parent && parent.querySelector(":scope > .thread-col > .thread-replies");
      if (nest) nest.append(el);
      else log.append(el);
    } else {
      const blank = emptyEl();
      if (blank) blank.remove();
      log.append(el);
    }
    if (byId) byId.set(idKey, el);
    return el;
  }

  function commentIds(nodes, into) {
    (nodes || []).forEach((node) => {
      into.add(String(node.id));
      commentIds(node.replies, into);
    });
  }

  function syncThread(payload, stick) {
    const shouldStick = stick || nearBottom();
    const keep = new Set();
    commentIds(payload.comments, keep);
    const existingMap = new Map();
    log.querySelectorAll("[data-comment-id]").forEach((el) => {
      const cid = el.dataset.commentId;
      if (!keep.has(cid)) el.remove();
      else existingMap.set(cid, el);
    });
    (payload.comments || []).forEach((node) => upsert(node, false, existingMap));
    if (typingEl) {
      const names = payload.typing || [];
      if (!names.length) {
        if (!typingEl.hidden) typingEl.hidden = true;
        if (typingEl.textContent) typingEl.textContent = "";
      } else {
        const nextTyping = names.length === 1 ? copy.typingOne(names[0]) : copy.typingMany(names.join(", "));
        if (typingEl.hidden) typingEl.hidden = false;
        if (typingEl.textContent !== nextTyping) typingEl.textContent = nextTyping;
      }
    }
    if (shouldStick) log.scrollTop = log.scrollHeight;
    refreshTimes();
  }

  function errorMessage(err, fallback) {
    if (err && err.status === 429) return copy.rateLimit;
    const errors = err && err.data && err.data.errors;
    if (errors && typeof errors === "object") {
      for (const list of Object.values(errors)) {
        if (Array.isArray(list) && list.length && list[0].message) {
          return list[0].message;
        }
      }
    }
    return fallback;
  }

  async function fetchJSON(url, options) {
    const headers = Object.assign({ Accept: "application/json", "X-CSRFToken": csrfToken() }, options && options.headers);
    const response = await fetch(url, Object.assign({ credentials: "same-origin" }, options, { headers }));
    const data = await response.json().catch(() => ({}));
    if (response.status === 401) {
      window.location.href = "/accounts/login/?next=" + encodeURIComponent(location.pathname + location.search);
      throw Object.assign(new Error("auth"), { data, status: 401 });
    }
    if (!response.ok || data.ok === false) {
      throw Object.assign(new Error("request failed"), { data, status: response.status });
    }
    return data;
  }

  function clearReply() {
    if (parentInput) parentInput.value = "";
    if (replying) replying.hidden = true;
  }

  function startReply(id, name) {
    if (!parentInput) return;
    parentInput.value = id;
    if (replying && replyingLabel) {
      replying.hidden = false;
      replyingLabel.textContent = copy.replyTo(name);
    }
    if (bodyInput) bodyInput.focus();
  }

  board.addEventListener("click", async (event) => {
    const replyBtn = event.target.closest(".thread-reply-btn");
    if (replyBtn) {
      event.preventDefault();
      startReply(replyBtn.dataset.parent, replyBtn.dataset.name);
      return;
    }
    const reactBtn = event.target.closest(".thread-react");
    if (reactBtn && !reactBtn.disabled && reactBtn.dataset.busy !== "1") {
      event.preventDefault();
      reactBtn.dataset.busy = "1";
      try {
        const data = await fetchJSON(reactUrl(reactBtn.dataset.comment), {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ emoji: reactBtn.dataset.emoji }),
        });
        const host = log.querySelector(`[data-comment-id="${data.id}"] .thread-reacts`);
        if (host) renderReactions(host, { id: data.id, reactions: data.reactions });
        pollEtag = "";
        pollDelay = POLL_MIN;
      } catch (err) {
        /* 401 redirect already handled in fetchJSON */
      } finally {
        delete reactBtn.dataset.busy;
      }
      return;
    }
    const del = event.target.closest("a.thread-delete");
    if (del) {
      event.preventDefault();
      if (!window.confirm(copy.confirmDelete)) return;
      try {
        await fetchJSON(del.href, { method: "POST" });
        const row = log.querySelector(`[data-comment-id="${del.dataset.delete}"]`);
        if (row) row.remove();
        pollEtag = "";
        pollDelay = POLL_MIN;
        if (!log.querySelector(".thread-msg")) {
          const p = document.createElement("p");
          p.className = "thread-empty";
          p.id = "thread-empty";
          p.textContent = lang === "ta" ? "இன்னும் பதில்கள் இல்லை. முதல் பதிலை நீங்கள் எழுதலாம்." : "No replies yet. Be the first to join this thread.";
          log.append(p);
        }
      } catch (err) {
        window.alert(errorMessage(err, copy.deleteFail));
      }
    }
  });

  const cancel = board.querySelector("#thread-reply-cancel");
  if (cancel) cancel.addEventListener("click", clearReply);

  let typingTimer;
  let lastTypingPing = 0;
  async function pingTyping(on) {
    if (!canReply) return;
    try {
      await fetchJSON(board.dataset.typingUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ typing: on }),
      });
    } catch (err) {
      /* typing is best-effort */
    }
  }

  if (bodyInput) {
    const fitBodyHeight = () => {
      resizeRaf = 0;
      bodyInput.style.height = "auto";
      bodyInput.style.height = Math.min(bodyInput.scrollHeight, 128) + "px";
    };
    bodyInput.addEventListener("input", () => {
      if (!resizeRaf && typeof window.requestAnimationFrame === "function") {
        resizeRaf = window.requestAnimationFrame(fitBodyHeight);
      } else if (typeof window.requestAnimationFrame !== "function") {
        fitBodyHeight();
      }
      if (bodyInput.value.trim()) {
        const now = Date.now();
        if (now - lastTypingPing > 4000) {
          lastTypingPing = now;
          pingTyping(true);
        }
        window.clearTimeout(typingTimer);
        typingTimer = window.setTimeout(() => pingTyping(false), 4000);
      } else {
        window.clearTimeout(typingTimer);
        pingTyping(false);
      }
    });
  }

  if (form) {
    let sending = false;
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (sending) return;
      sending = true;
      const sendBtn = form.querySelector(".thread-send");
      if (sendBtn) sendBtn.disabled = true;
      const payload = new FormData(form);
      try {
        const data = await fetchJSON(board.dataset.postUrl, { method: "POST", body: payload });
        if (data.thread) syncThread(data.thread, true);
        else if (data.comment) upsert(data.comment, Boolean(data.comment.parent_id));
        pollEtag = "";
        pollDelay = POLL_MIN;
        form.reset();
        if (bodyInput) {
          bodyInput.style.height = "";
          bodyInput.focus();
        }
        clearReply();
        pingTyping(false);
      } catch (err) {
        window.alert(errorMessage(err, copy.sendFail));
      } finally {
        sending = false;
        if (sendBtn) sendBtn.disabled = false;
      }
    });
  }

  async function poll() {
    window.clearTimeout(pollTimer);
    if (document.hidden || pollInFlight) return;
    if (typeof navigator !== "undefined" && navigator.onLine === false) return;
    pollInFlight = true;
    const ctrl = typeof AbortController !== "undefined" ? new AbortController() : null;
    pollController = ctrl;
    try {
      const headers = { Accept: "application/json" };
      if (pollEtag) headers["If-None-Match"] = pollEtag;
      const response = await fetch(board.dataset.threadUrl, {
        credentials: "same-origin",
        headers,
        signal: ctrl ? ctrl.signal : undefined,
      });
      const nextTag = response.headers.get("ETag");
      if (nextTag) pollEtag = nextTag;
      if (response.status === 304) {
        pollDelay = Math.min(POLL_MAX, Math.round(pollDelay * 1.2));
      } else if (response.ok) {
        const data = await response.json();
        syncThread(data, false);
        pollDelay = POLL_MIN;
      } else if (response.status === 429) {
        const retry = Number(response.headers.get("Retry-After"));
        pollDelay = Number.isFinite(retry) && retry > 0 ? retry * 1000 : 60000;
      }
    } catch (err) {
      if (err && err.name === "AbortError") return;
      pollDelay = Math.min(POLL_MAX, pollDelay + 2000);
    } finally {
      if (pollController === ctrl) pollController = null;
      pollInFlight = false;
    }
    if (!document.hidden) {
      pollTimer = window.setTimeout(poll, pollDelay);
    }
  }

  function startTimeLoop() {
    window.clearInterval(timeInterval);
    timeInterval = window.setInterval(refreshTimes, 30000);
  }

  function stopLiveLoops() {
    window.clearTimeout(pollTimer);
    window.clearTimeout(typingTimer);
    window.clearInterval(timeInterval);
    timeInterval = 0;
    if (resizeRaf && typeof window.cancelAnimationFrame === "function") {
      window.cancelAnimationFrame(resizeRaf);
      resizeRaf = 0;
    }
    if (pollController) {
      pollController.abort();
      pollController = null;
    }
    pollInFlight = false;
  }

  const bootstrap = document.querySelector("#thread-data");
  if (bootstrap) {
    try {
      const initial = JSON.parse(bootstrap.textContent);
      if (initial.typing) syncThread(initial, true);
    } catch (err) {
      /* server HTML already has the messages */
    }
  }
  log.scrollTop = log.scrollHeight;
  refreshTimes();
  if (!document.hidden) {
    pollTimer = window.setTimeout(poll, POLL_MIN);
    startTimeLoop();
  }
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      window.clearTimeout(pollTimer);
      window.clearInterval(timeInterval);
      timeInterval = 0;
    } else {
      startTimeLoop();
      refreshTimes();
      poll();
    }
  });
  window.addEventListener("online", () => {
    if (!document.hidden) poll();
  });
  window.addEventListener("pagehide", stopLiveLoops);
  window.addEventListener("pageshow", (event) => {
    if (!event.persisted) return;
    if (!document.hidden) {
      startTimeLoop();
      refreshTimes();
      poll();
    }
  });
})();
