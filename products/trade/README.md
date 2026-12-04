# Evolve Trade

Category **180**. Product ID: **evolvetrade**.

Import/export documents, packing and shipment records over ERPNext.

**Scope:** source-imported; Nigerian trade localization and workflow acceptance pending. Replace India-specific assumptions with verified Nigerian customs, FX, port and clearing-agent workflows. No live customs-system connector is supplied.

## Source and branding

This product uses the complete pinned sources listed in [profile.json](profile.json) and the repository source register. Shared foundations are imported once, then selected per Frappe site. The Evolve extension supplies this product’s name, website/login identity, favicon, navbar logo, app-rail labels and green theme. Internal app IDs, database names, upstream copyrights and licences are preserved.

The product’s own [wordmark](branding/logo.svg) is included for proposals, portal artwork and customer setup. Runtime Frappe pages use the shared Evolve icon and this product’s selected display name.

## Development setup

Follow [the shared Frappe setup](../_frappe/README.md) for the pinned Python 3.14 / Frappe 16.63.1 environment. Prepare this profile from the EVOLVE repository root:

```sh
python3 products/_frappe/attach_apps.py --bench /srv/evolve-trade-bench --profile trade
python3 products/_frappe/attach_apps.py --bench /srv/evolve-trade-bench --profile trade --apply
```

The helper prints its plan first and refuses to overwrite an existing app. In that initialized Bench, build the assets, create a separate site and install apps in the declared order:

```sh
bench setup requirements --node
bench build
bench new-site trade.example
bench --site trade.example set-config evolve_profile trade
bench --site trade.example install-app erpnext
bench --site trade.example install-app exim
bench --site trade.example install-app evolve_branding
bench --site trade.example execute evolve_branding.install.apply_branding
bench --site trade.example clear-cache
```

Use your actual hostname in place of the example. Configure Nigeria, NGN and Africa/Lagos in the site/company setup, then configure customer-specific taxes, permissions, units and payment reconciliation. No customers, default passwords, production credentials or live transactions are created by the import.

## Acceptance before deployment

Replace India-specific assumptions with verified Nigerian customs, FX, port and clearing-agent workflows. No live customs-system connector is supplied.

The import was checked for source completeness, retained licence hashes, profile/branding wiring and syntax. A running Bench, database migrations, end-to-end workflows and production acceptance were not executed in this import environment.

## EXIM compatibility

The imported EXIM `version-16` branch explicitly declares Frappe and ERPNext `>=16,<17`. This corrects the earlier research’s version-15 compatibility concern; the chosen commit and licence are in [UPSTREAM.json](exim/UPSTREAM.json). Its declared version range is compatible with this repository’s core major version, but migrations and business logic still require runtime qualification. Existing upstream Indian terminology and documents are retained for traceability and must be adapted for Nigerian use.
