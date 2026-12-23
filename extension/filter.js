(() => {
  "use strict";

  const storage = browser.storage.local;
  let revision = 0;

  function apply(enabled) {
    document.documentElement.toggleAttribute("data-postless-enabled", enabled !== false);
  }

  async function refresh() {
    const request = ++revision;
    try {
      const { enabled } = await storage.get("enabled");
      if (request === revision) apply(enabled);
    } catch {
      // Leave YouTube untouched if Firefox cannot read the preference.
      if (request === revision) apply(false);
    }
  }

  storage.onChanged.addListener(({ enabled }) => {
    if (enabled) {
      ++revision;
      apply(enabled.newValue);
    }
  });
  window.addEventListener("pageshow", event => {
    if (event.persisted) refresh();
  });
  refresh();
})();
