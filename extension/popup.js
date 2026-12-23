"use strict";

const control = document.querySelector("button");
const message = document.querySelector("#status");
const storage = browser.storage.local;
let hiding;

function display(enabled) {
  hiding = enabled !== false;
  control.setAttribute("aria-checked", String(hiding));
  message.textContent = hiding
    ? "On · Posts are hidden across YouTube."
    : "Off · Posts are visible as usual.";
}

storage.onChanged.addListener(({ enabled }) => {
  if (enabled) display(enabled.newValue);
});

storage.get("enabled").then(({ enabled }) => {
  if (hiding === undefined) display(enabled);
  control.disabled = false;
}).catch(() => {
  message.textContent = "Can’t read your setting. Reopen to retry.";
});

control.addEventListener("click", async () => {
  if (control.getAttribute("aria-busy") === "true") return;
  control.setAttribute("aria-busy", "true");
  try {
    const enabled = !hiding;
    await storage.set({ enabled });
    display(enabled);
  } catch {
    message.textContent = "Couldn’t save the change. Try again.";
  } finally {
    control.removeAttribute("aria-busy");
  }
});
