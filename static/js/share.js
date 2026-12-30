(() => {
  document.querySelectorAll("[data-share-copy]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const text = btn.getAttribute("data-share-copy") || "";
      const done = btn.getAttribute("data-copied") || "Copied";
      const restore = btn.textContent;
      const ok = () => {
        btn.textContent = done;
        window.setTimeout(() => {
          btn.textContent = restore;
        }, 2000);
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
    });
  });

  document.querySelectorAll("[data-web-share]").forEach((btn) => {
    if (!navigator.share) {
      btn.hidden = true;
      return;
    }
    btn.addEventListener("click", () => {
      navigator
        .share({
          title: btn.getAttribute("data-share-title") || "வேலைPechu",
          text: btn.getAttribute("data-share-text") || "",
          url: btn.getAttribute("data-share-url") || window.location.href,
        })
        .catch(() => {});
    });
  });
})();
