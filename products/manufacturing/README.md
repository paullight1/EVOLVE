# Evolve Manufacturing

Evolve Manufacturing is an Evolve deployment profile over the vendored Frappe v16 source set.
The complete upstream source is in `foundations/frappe/`; there is one shared
ERPNext implementation rather than a duplicate fork for every business product.

## Applications

`erpnext`, `evolve_branding`.

## Setup

Follow [the shared Frappe setup](../_frappe/README.md). Select the `manufacturing`
profile. Set identity before installing the branding extension:

```bash
bench --site your-site.example set-config evolve_profile manufacturing
bench --site your-site.example install-app evolve_branding
bench --site your-site.example execute evolve_branding.install.apply_branding
```

The entry path is `/app/manufacturing`. Internal application identifiers and DocTypes keep
their upstream names; the user-facing product identity is **Evolve Manufacturing**.
The green palette and logo come from the shared original Evolve branding app.

## Scope and acceptance

BOM, work order, material consumption, scrap/yield, production cost and finished goods.

Status: **source-imported; runtime setup and acceptance pending**. Import and branding do not certify the business
workflow, local compliance, integrations, backups, access controls or performance.

## Licence and provenance

See `profile.json` for source locations. Each imported foundation includes its
original licence and an `UPSTREAM.json` with its exact source tag and commit.
ERPNext and companion apps retain GPL/AGPL obligations; the original branding
extension's MIT licence does not replace them. Preserve upstream legal notices.
