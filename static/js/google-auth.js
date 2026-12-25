(function () {
  var cfg = document.getElementById("vp-google-auth");
  if (!cfg) return;

  var clientId = cfg.getAttribute("data-client-id") || "";
  var endpoint = cfg.getAttribute("data-endpoint") || "/accounts/google/";
  var csrfEndpoint = cfg.getAttribute("data-csrf-endpoint") || "/accounts/google/csrf/";
  var nextUrl = cfg.getAttribute("data-next") || "/";
  var enableOneTap = cfg.getAttribute("data-onetap") === "1";
  if (!clientId) return;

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

  function ensureCsrfToken() {
    var existing = getCookie("csrftoken");
    if (existing) return Promise.resolve(existing);
    return fetch(csrfEndpoint, { credentials: "same-origin" })
      .then(function (res) {
        return res.json();
      })
      .then(function (data) {
        return (data && data.csrfToken) || getCookie("csrftoken") || "";
      });
  }

  function handleCredentialResponse(response) {
    if (!response || !response.credential) return;
    ensureCsrfToken()
      .then(function (token) {
        return fetch(endpoint, {
          method: "POST",
          credentials: "same-origin",
          headers: {
            "Content-Type": "application/json",
            Accept: "application/json",
            "X-CSRFToken": token,
          },
          body: JSON.stringify({
            credential: response.credential,
            next: nextUrl,
          }),
        });
      })
      .then(function (res) {
        return res.json().then(function (data) {
          return { ok: res.ok, data: data };
        });
      })
      .then(function (result) {
        if (result.ok && result.data && result.data.redirect) {
          window.location.assign(result.data.redirect);
          return;
        }
        showError(
          (result.data && result.data.error) ||
            "Could not complete Google Sign-In. Please try email login."
        );
      })
      .catch(function () {
        showError("Network error during Google Sign-In. Please try again.");
      });
  }

  function initGoogle() {
    if (!window.google || !window.google.accounts || !window.google.accounts.id) {
      return false;
    }
    window.google.accounts.id.initialize({
      client_id: clientId,
      callback: handleCredentialResponse,
      auto_select: false,
      cancel_on_tap_outside: true,
      itp_support: true,
      context: "signin",
    });

    var containers = document.querySelectorAll("[data-google-btn]");
    containers.forEach(function (el) {
      var width = Math.min(Math.max(el.clientWidth || 320, 240), 380);
      window.google.accounts.id.renderButton(el, {
        type: "standard",
        theme: "outline",
        size: "large",
        text: el.getAttribute("data-text") || "continue_with",
        shape: "pill",
        logo_alignment: "left",
        width: width,
      });
    });

    if (enableOneTap) {
      window.google.accounts.id.prompt();
    }
    return true;
  }

  var tries = 0;
  function boot() {
    if (initGoogle()) return;
    tries += 1;
    if (tries < 40) {
      window.setTimeout(boot, 150);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
