# Evolve Water

Category **158**. Product ID: **evolvewater**.

BOMs, work orders, raw materials, finished batches, stock and quality inspection.

**Scope:** configured manufacturing foundation; water-production workflow acceptance pending. Configure sachet/bottle pack sizes, treatment and microbiology checks, batch traceability, yields, wastage and required factory records.

## Source and branding

This product uses the complete pinned sources listed in [profile.json](profile.json) and the repository source register. Shared foundations are imported once, then selected per Frappe site. The Evolve extension supplies this product’s name, website/login identity, favicon, navbar logo, app-rail labels and green theme. Internal app IDs, database names, upstream copyrights and licences are preserved.

The product’s own [wordmark](branding/logo.svg) is included for proposals, portal artwork and customer setup. Runtime Frappe pages use the shared Evolve icon and this product’s selected display name.

## Development setup

Follow [the shared Frappe setup](../_frappe/README.md) for the pinned Python 3.14 / Frappe 16.63.1 environment. Prepare this profile from the EVOLVE repository root:

```sh
python3 products/_frappe/attach_apps.py --bench /srv/evolve-water-bench --profile water
python3 products/_frappe/attach_apps.py --bench /srv/evolve-water-bench --profile water --apply
```

The helper prints its plan first and refuses to overwrite an existing app. In that initialized Bench, build the assets, create a separate site and install apps in the declared order:

```sh
bench setup requirements --node
bench build
bench new-site water.example
bench --site water.example set-config evolve_profile water
bench --site water.example install-app erpnext
bench --site water.example install-app evolve_branding
bench --site water.example execute evolve_branding.install.apply_branding
bench --site water.example clear-cache
```

Use your actual hostname in place of the example. Configure Nigeria, NGN and Africa/Lagos in the site/company setup, then configure customer-specific taxes, permissions, units and payment reconciliation. No customers, default passwords, production credentials or live transactions are created by the import.

## Acceptance before deployment

Configure sachet/bottle pack sizes, treatment and microbiology checks, batch traceability, yields, wastage and required factory records.

The import was checked for source completeness, retained licence hashes, profile/branding wiring and syntax. A running Bench, database migrations, end-to-end workflows and production acceptance were not executed in this import environment.
