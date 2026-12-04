# Evolve Waste

Category **155**. Product ID: **evolvewaste**.

Customer billing and collection receivables with the existing Fleetbase dispatch foundation.

**Scope:** foundation only; dedicated waste collection workflows not implemented. Recurring waste routes, bin inventory, missed-pickup handling, weighing, disposal-site reconciliation and a connected billing/dispatch adapter remain development work.

## Source and branding

This product uses the complete pinned sources listed in [profile.json](profile.json) and the repository source register. Shared foundations are imported once, then selected per Frappe site. The Evolve extension supplies this product’s name, website/login identity, favicon, navbar logo, app-rail labels and green theme. Internal app IDs, database names, upstream copyrights and licences are preserved.

The product’s own [wordmark](branding/logo.svg) is included for proposals, portal artwork and customer setup. Runtime Frappe pages use the shared Evolve icon and this product’s selected display name.

## Development setup

Follow [the shared Frappe setup](../_frappe/README.md) for the pinned Python 3.14 / Frappe 16.63.1 environment. Prepare this profile from the EVOLVE repository root:

```sh
python3 products/_frappe/attach_apps.py --bench /srv/evolve-waste-bench --profile waste
python3 products/_frappe/attach_apps.py --bench /srv/evolve-waste-bench --profile waste --apply
```

The helper prints its plan first and refuses to overwrite an existing app. In that initialized Bench, build the assets, create a separate site and install apps in the declared order:

```sh
bench setup requirements --node
bench build
bench new-site waste.example
bench --site waste.example set-config evolve_profile waste
bench --site waste.example install-app erpnext
bench --site waste.example install-app evolve_branding
bench --site waste.example execute evolve_branding.install.apply_branding
bench --site waste.example clear-cache
```

Use your actual hostname in place of the example. Configure Nigeria, NGN and Africa/Lagos in the site/company setup, then configure customer-specific taxes, permissions, units and payment reconciliation. No customers, default passwords, production credentials or live transactions are created by the import.

## Acceptance before deployment

Recurring waste routes, bin inventory, missed-pickup handling, weighing, disposal-site reconciliation and a connected billing/dispatch adapter remain development work.

The import was checked for source completeness, retained licence hashes, profile/branding wiring and syntax. A running Bench, database migrations, end-to-end workflows and production acceptance were not executed in this import environment.

## Dispatch foundation

The complete Fleetbase API, console, Fleet-Ops, Customer Portal and Navigator source already lives under [Evolve Delivery](../delivery/README.md). Use a separate instance/organization for waste operations. Its admin Branding settings can use **Evolve Waste** and `branding/logo.svg`; retain upstream legal attribution. This import does not silently convert the existing Delivery instance or claim to connect ERP billing to Fleetbase. The application-specific route, bin and weighing adapter is outstanding.
