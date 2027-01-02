(() => {
  const releaseAll = () => {
    document.querySelectorAll('button[aria-busy="true"]').forEach((btn) => {
      btn.disabled = false;
      btn.removeAttribute("aria-busy");
    });
  };

  window.addEventListener("pageshow", (ev) => {
    if (ev.persisted) releaseAll();
  });

  document.addEventListener("submit", (ev) => {
    const form = ev.target;
    if (!(form instanceof HTMLFormElement) || ev.defaultPrevented) return;
    if ((form.method || "get").toLowerCase() !== "post") return;
    const btn =
      (ev.submitter instanceof HTMLButtonElement && !ev.submitter.disabled ? ev.submitter : null) ||
      form.querySelector('button[type="submit"]:not([disabled])');
    if (!btn) return;
    window.setTimeout(() => {
      btn.disabled = true;
      btn.setAttribute("aria-busy", "true");
    }, 0);
    window.setTimeout(() => {
      btn.disabled = false;
      btn.removeAttribute("aria-busy");
    }, 8000);
  });
})();
