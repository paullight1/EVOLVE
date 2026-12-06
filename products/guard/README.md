# Evolve Guard

Category **170**. Product ID: **evolveguard**.

Employees, shifts, attendance, leave and payroll foundation for security firms.

**Scope:** first-party operational workflows added. Live deployment and database-backed acceptance are outstanding. See [field operations acceptance](../../docs/FIELD_OPERATIONS_ACCEPTANCE.md).

## Source and branding

This product uses the complete pinned sources listed in [profile.json](profile.json) and the repository source register. Shared foundations are imported once, then selected per Frappe site. The Evolve extension supplies this product’s name, website/login identity, favicon, navbar logo, app-rail labels and green theme. Internal app IDs, database names, upstream copyrights and licences are preserved.

The product’s own [wordmark](branding/logo.svg) is included for proposals, portal artwork and customer setup. Runtime Frappe pages use the shared Evolve icon and this product’s selected display name.

## Development setup

Follow [the shared Frappe setup](../_frappe/README.md) for the pinned Python 3.14 / Frappe 16.63.1 environment. Prepare this profile from the EVOLVE repository root:

```sh
python3 products/_frappe/attach_apps.py --bench /srv/evolve-guard-bench --profile guard
python3 products/_frappe/attach_apps.py --bench /srv/evolve-guard-bench --profile guard --apply
```

The helper prints its plan first and refuses to overwrite an existing app. In that initialized Bench, build the assets, create a separate site and install apps in the declared order:

```sh
bench setup requirements --node
bench build
bench new-site guard.example
bench --site guard.example set-config evolve_profile guard
bench --site guard.example install-app erpnext
bench --site guard.example install-app hrms
bench --site guard.example install-app evolve_field_ops
bench --site guard.example install-app evolve_branding
bench --site guard.example execute evolve_branding.install.apply_branding
bench --site guard.example clear-cache
```

Use your actual hostname in place of the example. Configure Nigeria, NGN and Africa/Lagos in the site/company setup, then configure customer-specific taxes, permissions, units and payment reconciliation. No customers, default passwords, production credentials or live transactions are created by the import.

## Guard operations

Open `/app/evolve-guard-shift`. Assign **Evolve Guard Manager** to roster
administrators and **Evolve Guard Officer** to guards. Managers also need
appropriate HR/Employee and ERPNext Customer read permissions.

1. Create active client posts and checkpoint codes.
2. Link each guard's active Employee record to their enabled user account
   with the Officer role. Assign a future shift (maximum 24 hours) at a post.
   The server rejects overlapping assignments for the same employee and
   snapshots the active checkpoint codes.
3. The assigned officer starts within the planned shift window, records each
   checkpoint and its evidence reference once, and logs incident summaries.
4. The officer finishes after all checkpoints are recorded; the manager can
   abort an incomplete shift with a reason and resolve incidents separately.
5. Patrol history displays append-only operational events and the actor.
   Officers are restricted to their own assignments and related events.

These are authenticated staff attestations, not verified QR/NFC scans or
GPS/anti-spoof proof. Incident logging and manager resolution do not send
automatic emergency alerts. HRMS remains the payroll/attendance foundation;
no automatic wage calculation, client billing or emergency dispatch is made.

## Acceptance before deployment

See [the mandatory live acceptance checklist](../../docs/FIELD_OPERATIONS_ACCEPTANCE.md). Offline policy and mocked adapter tests do not prove Frappe permissions, locking or concurrency. No production environment or customer data was provisioned.
