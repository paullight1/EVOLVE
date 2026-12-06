# Evolve Funeral & Mortuary — operational module v0.1

This is first-party application code, not a renamed ERP profile. Use separate
Frappe sites/databases per legal operator and set the profile before installing.
No real personal data or credentials are provisioned. Assign the two Care roles
only to trained staff; supervisors (and system managers) can authorize,
revoke, hold, clear and release. Operators can register, receive/admit,
transfer and schedule. Both roles can read history. Record verified document
references, not medical details or copies of identity documents.

| Workflow | Expected behavior |
| --- | --- |
| Register | Unique external case reference, immutable identity fields, revision zero and initial event |
| Funeral receive | Registered → In Custody without a storage assignment |
| Mortuary admit | Registered → In Custody; one enabled empty bay is reserved |
| Transfer | Atomically free previous bay and reserve target; occupied or disabled targets fail |
| Authorize / revoke | Supervisor only; reference required; no authorization changes after release |
| Hold / clear | Supervisor only; references recorded; active hold blocks release |
| Release | Requires In Custody, active verified authorization and no hold; records handoff reference and frees bay |
| Funeral schedule / complete | Future schedule and location; completion only after scheduled time and release |
| History | Server-created actor/time, unique per-case revision, read-only to staff; ordinary deletion blocked |

## Install on a dedicated development site

Use the existing shared Bench guide and the profile-specific README.
Set evolve_profile to funeral or mortuary before installing evolve_care.
Install ERPNext, evolve_care, then evolve_branding; open
/app/evolve-care-case. On an existing Bench attach only missing apps, install
evolve_care, build assets, migrate and clear cache. Do not overwrite a running
Bench or modify an existing customer database without backup and approval.

## Required live acceptance (not completed by offline tests)

1. Fresh installation and migration on the pinned Python 3.14 / Frappe 16 stack.
2. Verify role creation, login and navigation with separate operator, supervisor
   and unrelated accounts; verify direct REST writes, delete, share and export
   are denied for ordinary staff. Check restricted file/backup access separately.
3. Use synthetic identities to execute every lifecycle and verify events.
4. Send simultaneous admissions/transfers for the same bay from separate
   connections: one succeeds, the other must fail without an orphaned occupancy
   or event. Verify stale revisions and transactional rollback after forced
   event insertion failure. Validate timezone handling in Africa/Lagos.
5. Verify backups and restore, data retention/authorized correction procedures,
   facility operating policies and any local legal/clinical release requirements.

Remaining: audited identity correction/retention and attachments, multi-branch
access within a site, clinical refrigeration monitoring, service resource
conflict checks, accounts/invoicing linkage, payments, production security
review and complete Frappe runtime verification. A reference is not legal
authorization by itself. System/database administrators remain privileged;
this audit trail is application-append-only, not cryptographically immutable.

Offline unit tests: python3 -m unittest discover -s products/funeral/tests -v.
The pure transition and storage rules, schema permissions and profile wiring
are checked. Adapter tests simulate permissions, row-lock ordering, stale
revisions, audit insertion failure and rollback. They do not prove actual
framework permission or locking behavior.
