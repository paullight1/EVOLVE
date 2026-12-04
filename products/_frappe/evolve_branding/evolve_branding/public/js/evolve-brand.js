/* Evolve identity for Desk and standalone upstream SPA entry points. */
(() => {
  "use strict";
  const logo = "/assets/evolve_branding/images/evolve-mark.svg";
  function identity() {
    return window.EVOLVE_BRAND || window.frappe?.boot?.evolve_branding || {
      name: document.querySelector('meta[name="application-name"]')?.content || "Evolve",
      logo,
    };
  }
  function apply() {
    const brand = identity();
    const current = document.title;
    const suffix = ` | ${brand.name}`;
    const clean = current.replace(/(?:\s*\|\s*|\s+-\s+)(?:Frappe CRM|Frappe HR|Frappe Education|ERPNext|Frappe)$/, "");
    const upstreamOnly = /^(?:Frappe(?: CRM| HR| Education)?|ERPNext|Patient Portal|Roster)$/;
    const target = !clean || upstreamOnly.test(clean) ? brand.name : clean.includes(brand.name) ? clean : clean + suffix;
    if (document.title !== target) document.title = target;
    for (const link of document.querySelectorAll('link[rel="icon"],link[rel="shortcut icon"]')) {
      if (link.getAttribute("href") !== logo) link.setAttribute("href", logo);
      link.type = "image/svg+xml";
    }
    for (const image of document.querySelectorAll(".navbar-home img,.navbar-brand img")) {
      if (image.getAttribute("src") !== logo) image.setAttribute("src", logo);
      image.alt = brand.name;
    }
    let meta = document.querySelector('meta[name="application-name"]');
    if (!meta) { meta = document.createElement("meta"); meta.name = "application-name"; document.head.append(meta); }
    meta.content = brand.name;
  }
  function start() {
    apply();
    const title = document.querySelector("title");
    if (title) new MutationObserver(apply).observe(title, {childList: true, characterData: true, subtree: true});
    window.frappe?.router?.on?.("change", apply);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start, {once: true});
  else start();
})();

