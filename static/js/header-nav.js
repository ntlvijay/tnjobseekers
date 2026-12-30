(() => {
  const desktopQuery = window.matchMedia("(min-width: 1200px)");
  const desktop = document.querySelector(".nav-desktop");
  const drawer = document.querySelector(".nav-drawer");
  const panel = drawer && drawer.querySelector(".nav-panel");
  const toggle = drawer && drawer.querySelector(".nav-toggle");
  let openListenersBound = false;

  function setHidden(el, hidden) {
    if (!el) return;
    if (el.hidden === hidden && el.inert === hidden) return;
    el.hidden = hidden;
    el.inert = hidden;
    if (hidden) el.setAttribute("aria-hidden", "true");
    else el.removeAttribute("aria-hidden");
  }

  function onKeyDown(event) {
    if (event.key !== "Escape" || !drawer.open || desktopQuery.matches) return;
    drawer.open = false;
    if (toggle) toggle.focus();
  }

  function onPointerDown(event) {
    if (!drawer.open || desktopQuery.matches) return;
    if (!drawer.contains(event.target)) drawer.open = false;
  }

  function syncOpenListeners(open) {
    if (open && !openListenersBound) {
      document.addEventListener("keydown", onKeyDown);
      document.addEventListener("pointerdown", onPointerDown, { passive: true });
      openListenersBound = true;
    } else if (!open && openListenersBound) {
      document.removeEventListener("keydown", onKeyDown);
      document.removeEventListener("pointerdown", onPointerDown);
      openListenersBound = false;
    }
  }

  function syncPanel() {
    if (!panel || !drawer) return;
    const open = drawer.open && !desktopQuery.matches;
    setHidden(panel, !open);
    if (toggle) toggle.setAttribute("aria-expanded", open ? "true" : "false");
    syncOpenListeners(open);
  }

  function syncLayout() {
    const wide = desktopQuery.matches;
    setHidden(desktop, !wide);
    setHidden(drawer, wide);
    if (wide && drawer) drawer.open = false;
    syncPanel();
  }

  if (drawer) {
    drawer.addEventListener("toggle", syncPanel);
    window.addEventListener("pagehide", () => {
      if (drawer.open) {
        drawer.open = false;
        syncPanel();
      }
    });
  }

  if (desktopQuery.addEventListener) {
    desktopQuery.addEventListener("change", syncLayout);
  } else if (desktopQuery.addListener) {
    desktopQuery.addListener(syncLayout);
  }

  syncLayout();
})();
