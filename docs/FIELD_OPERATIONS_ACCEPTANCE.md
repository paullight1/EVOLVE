# Evolve Waste, Guard and Aquaculture — implementation and live acceptance

This change adds executable first-party modules to the existing open-source
foundations. It does not deploy services, use customer records, purchase
hardware, change existing customer data or claim legal/industry certification.

## Architecture

Waste and Guard use the shared Frappe extension
`products/_frappe/evolve_field_ops` with eight standard DocTypes, native Desk
forms, distinct role sets, POST-only operational actions and event records.
Set `evolve_profile` before installing on a separate site. Both role sets
are registered to allow schema sync; only assign the relevant product roles.
Each product is isolated in its own site/database. Waste operators can read
all Waste jobs within their site; Guard officers are restricted to the
assigned user on shifts and events by list and document permission hooks.
System/DB administrators remain privileged. Do not install unreviewed custom
roles, scripts or DocPerm overrides.

Aquaculture uses the original Drupal module in
`products/aquaculture/modules/evolve_aquaculture` with a batch table, unique
animal asset reference, immutable-by-application event table and native
Form API pages. Every view/action verifies access to both linked farmOS assets.
Fixed-point amounts use grams and kobo; samples and FCR are estimates.
Separate farmOS site/database per operator. No raw batch or ledger JSON API
is exposed by the module.

## Waste acceptance

- Install on a pinned Frappe 16 / ERPNext / Python 3.14 Bench; confirm role
  creation, route/collection forms, and native ERP Customer/Invoice lookups.
- Generate a scheduled day for an active route; repeat and verify one job
  and event per bin/date. Check incorrect weekdays, disabled bins and routes,
  overlapping generation requests and route reassignments.
- Use operator and manager accounts to collect, miss, reopen, dispose and
  link an invoice. Verify net grams and immutable history, stale revision
  rejection, future pickup rejection and transaction rollback on event failure.
- Concurrent route generation and bin edits must not produce duplicated
  occurrences; verify native SQL unique constraints. Verify invoice customer,
  submission and return constraints. Test permissions through direct REST.
- Live Fleetbase adapter, automatic route schedule, per-truck aggregated
  weigh tickets, service subscriptions, actual invoicing, payment reconciliation,
  route optimization and offline capture remain separate work.

## Guard acceptance

- Install HRMS before the extension. Test manager Employee/Customer access,
  officer assignment, enabled account and active employee checks, checkpoint
  snapshot, overnight shifts and 24-hour cap.
- Simultaneously assign overlapping shifts to the same employee from separate
  connections; only one overlapping assignment may succeed.
- As an assigned officer, start, visit, log incidents and finish. Check
  duplicate/out-of-plan visits, late starts/visits, incomplete shifts, manager
  abort and incident resolution. Try direct writes, list queries, link searches
  and REST reads against another officer and another profile. Check that no
  unrelated record is exposed; role permissions must be verified on the
  actual runtime, not inferred from the mocked tests.
- Incident evidence is manual; secure QR/NFC/GPS proof, device attestation,
  alerts, dispatch, periodic patrol rounds, payroll integration, client billing
  and offline mobile operations remain unimplemented.

## Aquaculture acceptance

- Install on a real farmOS/Drupal 10 test site with synthetic assets and users.
  Verify schema and route/menu installation, role grants, form rendering,
  native asset access, and denied access for an unrelated user.
- Register one batch per animal asset. Reject missing, wrong-bundle, inactive,
  or inaccessible assets. Check simultaneous registrations using the same
  animal asset and ensure the unique constraint is enforced.
- Record stocking, feed, samples, mortality, water readings and partial/final
  harvest. Verify exact grams/kobo, counts, biomass, FCR and configured flag
  calculations. Check stale revisions, rollback on event insert failure and
  concurrent submissions in separate database sessions.
- Verify native asset retention, backups/restoration, operational correction
  procedures, permissions and audit record retention. No native farmOS
  inventory posting, external accounting, grading/splitting, threshold change,
  sensor or offline synchronization is delivered.

## Automated coverage and gate

Run Python domain/adapter tests and PHP domain tests plus syntax checks through
the Field Operations CI workflow. PHP repository tests also simulate asset access, a
compare-and-swap conflict, unique batch identity and transaction rollback.
The adapter tests are simulated and pure
ledger tests are framework-independent. They are not substitutes for actual
Frappe or Drupal database, security, installation and browser acceptance.
