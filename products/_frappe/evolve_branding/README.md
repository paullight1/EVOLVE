# Evolve branding extension

An original Frappe v16 app that applies an Evolve product profile to website/login
identity, navigation, the app rail, page titles, favicon and CSS. It uses public
boot and website hooks and official Website/Navbar/CRM settings. App and DocType
identifiers remain unchanged so integrations and migrations keep working.

Install this app **after** the selected upstream apps. Set the site's profile
before installation, for example:

```bash
bench --site retail.example.com set-config evolve_profile retail
bench --site retail.example.com install-app evolve_branding
bench --site retail.example.com execute evolve_branding.install.apply_branding
bench --site retail.example.com clear-cache
```

Changing `evolve_profile` and running `apply_branding` updates identity without
creating users, companies, financial entries or sample business data. Branding
is deliberately reapplied after migration. Client-specific logos require a
separate customization; do not edit upstream licence or attribution files.

Standalone CRM, HR, Education and patient-portal entries receive narrow,
recorded source patches because they do not all inherit Frappe website hooks.
See `../branding-patches.json` and each source's `UPSTREAM.json`.

The extension licence is MIT. Every upstream application retains its own
licence. This package has been checked offline; live database migrations,
frontend builds and product business workflows remain deployment checks.

