# Evolve Invoice

Category **179**. Product ID: **evolveinvoice**.

ERPNext invoicing with Navari’s Nigeria DigiTax integration and NRS settings.

**Scope:** source-imported; provider onboarding and compliance acceptance pending. Requires the business’s provider agreement, credentials, tax identity, sandbox validation and reconciliation. Source import does not confer tax certification.

## Source and branding

This product uses the complete pinned sources listed in [profile.json](profile.json) and the repository source register. Shared foundations are imported once, then selected per Frappe site. The Evolve extension supplies this product’s name, website/login identity, favicon, navbar logo, app-rail labels and green theme. Internal app IDs, database names, upstream copyrights and licences are preserved.

The product’s own [wordmark](branding/logo.svg) is included for proposals, portal artwork and customer setup. Runtime Frappe pages use the shared Evolve icon and this product’s selected display name.

## Development setup

Follow [the shared Frappe setup](../_frappe/README.md) for the pinned Python 3.14 / Frappe 16.63.1 environment. Prepare this profile from the EVOLVE repository root:

```sh
python3 products/_frappe/attach_apps.py --bench /srv/evolve-invoice-bench --profile invoice
python3 products/_frappe/attach_apps.py --bench /srv/evolve-invoice-bench --profile invoice --apply
```

The helper prints its plan first and refuses to overwrite an existing app. In that initialized Bench, build the assets, create a separate site and install apps in the declared order:

```sh
bench setup requirements --node
bench build
bench new-site invoice.example
bench --site invoice.example set-config evolve_profile invoice
bench --site invoice.example install-app erpnext
bench --site invoice.example install-app nigeria_compliance_via_digitax
bench --site invoice.example install-app evolve_branding
bench --site invoice.example execute evolve_branding.install.apply_branding
bench --site invoice.example clear-cache
```

Use your actual hostname in place of the example. Configure Nigeria, NGN and Africa/Lagos in the site/company setup, then configure customer-specific taxes, permissions, units and payment reconciliation. No customers, default passwords, production credentials or live transactions are created by the import.

## Acceptance before deployment

Requires the business’s provider agreement, credentials, tax identity, sandbox validation and reconciliation. Source import does not confer tax certification.

The import was checked for source completeness, retained licence hashes, profile/branding wiring and syntax. A running Bench, database migrations, end-to-end workflows and production acceptance were not executed in this import environment.

## Nigeria e-invoicing integration

The imported [DigiTax app guide](digitax/README.md) documents **NRS Settings**, customer and item synchronization, invoice submission/status fields and retry handling. The selected `version-16` source declares Frappe `>=16,<17` and Python `>=3.14`. Configure a provider-approved test environment before enabling submissions. API credentials belong in site settings, never in this repository. Check currently applicable requirements with NRS and the selected provider before claiming a deployment is compliant.
