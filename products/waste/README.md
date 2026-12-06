# Evolve Waste

Category **155**. Product ID: **evolvewaste**.

Customer billing and collection receivables with the existing Fleetbase dispatch foundation.

**Scope:** first-party operational workflows added. Live deployment and database-backed acceptance are outstanding. See [field operations acceptance](../../docs/FIELD_OPERATIONS_ACCEPTANCE.md).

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
bench --site waste.example install-app evolve_field_ops
bench --site waste.example install-app evolve_branding
bench --site waste.example execute evolve_branding.install.apply_branding
bench --site waste.example clear-cache
```

Use your actual hostname in place of the example. Configure Nigeria, NGN and Africa/Lagos in the site/company setup, then configure customer-specific taxes, permissions, units and payment reconciliation. No customers, default passwords, production credentials or live transactions are created by the import.

## Collection operations

Open `/app/evolve-waste-route`. Assign **Evolve Waste Manager** to route
administrators and **Evolve Waste Operator** to collection staff. Managers
also need appropriate ERPNext Customer and Sales Invoice read access.

1. Register a route, service weekday and active customer bins.
2. Generate a date-specific collection day. Each active bin gets at most
   one pickup for the date; repeated generation is idempotent.
3. Operators record collection or missed-pickup evidence. A manager may
   reopen a missed pickup without creating another occurrence.
4. Record disposal site, gross and tare weight in whole grams, and weigh
   ticket reference. The server calculates net weight.
5. A manager may link an existing submitted, non-return Sales Invoice for
   that customer, or record an external dispatch reference before collection.

Open the pickup record's Collection history for actor, timestamp and revision.
The schedule is generated explicitly (no automated scheduler). Retry keeps the
original occurrence date. Weight is per recorded pickup; do not duplicate a
truck-level weigh ticket across multiple bins. Fleetbase remains available
under Evolve Delivery, but dispatch synchronization and automated billing are
not implemented. Invoice links are not line-level or payment reconciliation.

## Acceptance before deployment

See [the mandatory live acceptance checklist](../../docs/FIELD_OPERATIONS_ACCEPTANCE.md). Offline policy and mocked adapter tests do not prove Frappe permissions, locking or concurrency. No production environment or customer data was provisioned.
