# Evolve Retail

Evolve Retail is an Evolve deployment profile over the vendored Frappe v16 source set.
The complete upstream source is in `foundations/frappe/`; there is one shared
ERPNext implementation rather than a duplicate fork for every business product.

## Applications

`erpnext`, `evolve_retail`, `evolve_branding`.

## Setup

Follow [the shared Frappe setup](../_frappe/README.md). Select the `retail`
profile. Set identity before installing the branding extension:

```bash
bench --site your-site.example set-config evolve_profile retail
bench --site your-site.example install-app evolve_retail
bench --site your-site.example install-app evolve_branding
bench --site your-site.example execute evolve_branding.install.apply_branding
```

The entry path is `/app/point-of-sale`. Internal application identifiers and DocTypes keep
their upstream names; the user-facing product identity is **Evolve Retail**.
The green palette and logo come from the shared original Evolve branding app.

## Manager operations

Open `/app/evolve-retail-operations` from Desk or search for **Evolve Retail Operations**.
Choose a company, inclusive posting-date range (up to 31 days), and optionally a leaf
warehouse and low-stock threshold. The page reviews posted POS sales/returns, closing
entry status and recorded payment-mode discrepancies, current open shifts, and current
low-stock bins. It never creates or changes an invoice, closing entry or stock record.
See [operations and acceptance](OPERATIONS.md) for permissions, accounting definitions,
limitations and the live acceptance checklist.

For an existing retail Bench, register only the new app: copy `evolve_retail/` into
`apps/evolve_retail/`, install it with the Bench environment's `pip install -e`, add
`evolve_retail` to `sites/apps.txt` once, then run `bench --site <site> install-app evolve_retail`
(or `migrate` when already installed), `bench build`, and restart the deployment.
Keep the current POS entry route unchanged.

## Scope and acceptance

POS sale, return, cash close and stock/account reconciliation.

Status: **operations extension added; database-backed acceptance pending**. Import and branding do not certify the business
workflow, local compliance, integrations, backups, access controls or performance.

## Licence and provenance

See `profile.json` for source locations. Each imported foundation includes its
original licence and an `UPSTREAM.json` with its exact source tag and commit.
ERPNext and companion apps retain GPL/AGPL obligations; the original branding
extension's MIT licence does not replace them. Preserve upstream legal notices.
