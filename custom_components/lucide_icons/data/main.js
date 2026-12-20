// Raywell fork of karlis-vagalis/hass-lucide-icons. See LICENSE.
(() => {
  const domain = "lucide_icons";
  const cache = new Map();
  async function load(name) {
    const response = await fetch("/" + domain + "/icons/" + encodeURIComponent(name) + ".svg?rw=1");
    if (!response.ok) throw new Error("Lucide icon missing");
    const svg = new DOMParser().parseFromString(await response.text(), "image/svg+xml");
    const path = svg.querySelector("svg > path");
    if (!path || !path.hasAttribute("d")) throw new Error("Invalid Lucide icon");
    return path;
  }
  async function getIcon(name, size) {
    if (!/^[a-z0-9][a-z0-9-]*$/.test(name)) return {};
    if (!cache.has(name)) cache.set(name, load(name));
    try {
      const path = await cache.get(name);
      return {path: path.getAttribute("data-d-" + size) || path.getAttribute("d"),
              viewBox: "0 0 24 24"};
    } catch {
      cache.delete(name);
      return {};
    }
  }
  let listing;
  async function getIconList() {
    if (!listing) listing = fetch("/" + domain + "/list").then(response => {
      if (!response.ok) throw new Error("Lucide list unavailable");
      return response.json();
    }).catch(error => {listing = undefined; throw error;});
    return listing;
  }
  window.customIcons = window.customIcons || {};
  window.customIconsets = window.customIconsets || {};
  for (const size of [24, 36, 48]) {
    const prefix = size === 24 ? "lucide" : "lucide" + size;
    const handler = name => getIcon(name, size);
    window.customIcons[prefix] = {getIcon: handler, getIconList};
    window.customIconsets[prefix] = handler;
  }
})();
