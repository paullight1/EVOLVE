/* Evolve Membership; preserve CiviCRM notices and the page's functional title. */
(() => {
  const apply = () => {
    const brand = window.CRM && CRM.vars && CRM.vars.evolveMembership;
    const root = document.querySelector('#crm-container');
    if (!brand || !root) return;
    if (!document.title.includes(brand.name)) document.title = `${brand.name} · ${document.title}`;
    if (!root.querySelector('#evolve-membership-brand')) {
      const bar = document.createElement('div');
      bar.id = 'evolve-membership-brand';
      const logo = document.createElement('img');
      logo.src = brand.logoUrl;
      logo.alt = brand.name;
      logo.width = 260;
      logo.height = 45;
      bar.appendChild(logo);
      root.prepend(bar);
    }
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', apply, {once: true});
  else apply();
  if (window.CRM && CRM.$) CRM.$(document).on('crmLoad.evolveMembership', apply);
})();
