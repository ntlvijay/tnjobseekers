(function () {
  var cfg = document.getElementById("vp-google-auth");
  if (!cfg) return;

  var clientId = cfg.getAttribute("data-client-id") || "";
  var endpoint = cfg.getAttribute("data-endpoint") || "/accounts/google/";
  var csrfEndpoint = cfg.getAttribute("data-csrf-endpoint") || "/accounts/google/csrf/";
  var nextUrl = cfg.getAttribute("data-next") || "";
  var uiLang = cfg.getAttribute("data-lang") || "en";
  var enableOneTap = cfg.getAttribute("data-onetap") === "1";
  if (!clientId) return;

  var inFlight = false;

  var MSG_GENERIC =
    uiLang === "ta"
      ? "Google உள்நுழைவை முடிக்க முடியவில்லை. மின்னஞ்சல் மூலம் உள்நுழையவும்."
      : "Could not complete Google Sign-In. Please try email login.";
  var MSG_NETWORK =
    uiLang === "ta"
      ? "இணையத் தொடர்பு பிழை. மீண்டும் முயற்சிக்கவும்."
      : "Network error during Google Sign-In. Please try again.";

  function getCookie(name) {
    var prefix = name + "=";
    var parts = (document.cookie || "").split(";");
    for (var i = 0; i < parts.length; i++) {
      var item = parts[i].trim();
      if (item.indexOf(prefix) === 0) {
        return decodeURIComponent(item.slice(prefix.length));
      }
    }
    return "";
  }

  function showError(msg) {
    var boxes = document.querySelectorAll("[data-google-err]");
    boxes.forEach(function (el) {
      el.textContent = msg;
      el.hidden = false;
    });
  }

  function clearError() {
    var boxes = document.querySelectorAll("[data-google-err]");
    boxes.forEach(function (el) {
      el.textContent = "";
      el.hidden = true;
    });
  }

  function fetchFreshCsrfToken() {
    return fetch(csrfEndpoint, {
      credentials: "same-origin",
      cache: "no-store",
    })
      .then(function (res) {
        return res.json();
      })
      .then(function (data) {
        return (data && data.csrfToken) || getCookie("csrftoken") || "";
      });
  }

  function ensureCsrfToken() {
    var existing = getCookie("csrftoken");
    if (existing) return Promise.resolve(existing);
    return fetchFreshCsrfToken();
  }

  function postCredential(credential, token) {
    return fetch(endpoint, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
        "X-CSRFToken": token,
      },
      body: JSON.stringify({
        credential: credential,
        next: nextUrl,
      }),
    }).then(function (res) {
      return res.text().then(function (raw) {
        var data = null;
        try {
          data = raw ? JSON.parse(raw) : null;
        } catch (_err) {
          data = null;
        }
        return { ok: res.ok, status: res.status, data: data };
      });
    });
  }

  function handleCredentialResponse(response) {
    if (!response || !response.credential || inFlight) return;
    inFlight = true;
    clearError();

    ensureCsrfToken()
      .then(function (token) {
        return postCredential(response.credential, token);
      })
      .then(function (result) {
        // Retry once with a fresh CSRF cookie if the page had a stale token (403 non-JSON).
        if (result.status === 403 && !result.data) {
          return fetchFreshCsrfToken().then(function (freshToken) {
            return postCredential(response.credential, freshToken);
          });
        }
        return result;
      })
      .then(function (result) {
        if (result.ok && result.data && result.data.redirect) {
          window.location.assign(result.data.redirect);
          return;
        }
        inFlight = false;
        showError((result.data && result.data.error) || MSG_GENERIC);
      })
      .catch(function () {
        inFlight = false;
        showError(MSG_NETWORK);
      });
  }

  var initialized = false;

  function initGoogle() {
    if (initialized) return true;
    if (!window.google || !window.google.accounts || !window.google.accounts.id) {
      return false;
    }
    initialized = true;
    window.google.accounts.id.initialize({
      client_id: clientId,
      callback: handleCredentialResponse,
      auto_select: false,
      cancel_on_tap_outside: true,
      itp_support: true,
      use_fedcm_for_prompt: true,
      context: "signin",
    });

    // Batch layout reads before writing rendered GSI iframes to avoid layout thrashing.
    var containers = Array.prototype.slice.call(document.querySelectorAll("[data-google-btn]"));
    var widths = containers.map(function (el) {
      return Math.min(Math.max(Math.floor(el.clientWidth || 280), 220), 360);
    });
    for (var i = 0; i < containers.length; i += 1) {
      var el = containers[i];
      window.google.accounts.id.renderButton(el, {
        type: "standard",
        theme: "outline",
        size: "large",
        text: el.getAttribute("data-text") || "continue_with",
        shape: "pill",
        logo_alignment: "left",
        width: widths[i],
      });
    }

    if (enableOneTap) {
      window.google.accounts.id.prompt();
    }
    return true;
  }

  var tries = 0;
  var bootTimer = 0;
  function retryBoot() {
    if (initialized) return;
    if (initGoogle()) return;
    tries += 1;
    if (tries < 12) {
      var delay = tries < 4 ? 150 : tries < 8 ? 300 : 600;
      bootTimer = window.setTimeout(retryBoot, delay);
    }
  }

  function boot() {
    if (!enableOneTap && !document.querySelector("[data-google-btn]")) return;
    if (initGoogle()) return;
    var gsiScript = document.querySelector('script[src*="accounts.google.com/gsi/client"]');
    if (gsiScript) {
      gsiScript.addEventListener(
        "load",
        function () {
          window.clearTimeout(bootTimer);
          initGoogle();
        },
        { once: true }
      );
    }
    retryBoot();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
