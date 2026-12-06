# Evolve Frappe business suite

Twenty-five Evolve product profiles share the pinned Frappe source family and
the Lending, DigiTax Nigeria and EXIM extensions. Each customer can use a separate Frappe site
and database. One profile does not require exposing every product to that user.

## Pinned sources

| Source | Tag | Application identifier |
|---|---|---|
| Frappe framework | v16.63.1 | frappe |
| ERPNext | v16.62.0 | erpnext |
| Frappe HR | v16.60.2 | hrms |
| Frappe CRM | v16.7.0 | crm |
| Frappe Education | v16.1.0 | education |
| Marley | v16.10.0 | healthcare |

The checked manifests' version ranges overlap: Frappe >=16.60,<17 and ERPNext
>=16.50,<17 satisfy these selected companion apps. ERPNext requires Python
>=3.14. This is a declared-dependency check, not an executed compatibility test.
Exact commits and licence files are in each `UPSTREAM.json`.

## Prepare a development Bench

Install Python 3.14, a matching supported Node/Yarn toolchain, MariaDB, Redis,
Frappe Bench and Frappe's native dependencies on a dedicated development host.
Consult the pinned framework installation documentation for runtime versions.
Do not use a disposable demo image as the production deployment plan.

Initialize Bench using the exact vendored framework tag:

```bash
bench init --frappe-path https://github.com/frappe/frappe.git --frappe-branch v16.63.1 --python python3.14 evolve-bench
```

The full matching framework is also stored in `foundations/frappe/frappe` for
review and controlled updates. The initialization above creates Bench's required
framework environment. The other applications are installed from this Evolve
checkout, including the recorded branding changes, rather than re-downloading
unmodified upstream app sources.

Plan a profile import (replace paths with your checkout and Bench locations):

```bash
python3 products/_frappe/attach_apps.py --bench /srv/evolve-bench --profile accounting
python3 products/_frappe/attach_apps.py --bench /srv/evolve-bench --profile accounting --apply
```

The script refuses to overwrite an existing app. It copies source into the
Bench, installs Python packages and registers application names in apps.txt.
It does not create a site, user, company, default password or live business data.
For later profile additions, review/register only missing apps; the initial
import command deliberately refuses to overwrite an established environment.

Inside that Bench:

```bash
bench setup requirements --node
bench build
bench new-site your-site.example
bench --site your-site.example set-config evolve_profile accounting
bench --site your-site.example install-app erpnext
bench --site your-site.example install-app evolve_branding
bench --site your-site.example execute evolve_branding.install.apply_branding
bench --site your-site.example clear-cache
bench start
```

`bench new-site` asks for local administrator/database credentials; none are
hard-coded. For School/HR/CRM/Healthcare/Property, install the additional apps
listed in `products/<product>/profile.json` between ERPNext and the branding
extension. Marley is installed as **healthcare**, not marley.

## Branding and updates

The original `evolve_branding` app supplies Evolve names, app-rail labels, website
and login identity, navbar logo, green CSS, title and favicon. The profile is
site-specific. Standalone upstream SPAs have narrow entry/template/logo changes
recorded in `branding-patches.json` and per-source `UPSTREAM.json`; core business
logic and internal package names are preserved. The Education asset symlink
uses a portable relative path to its application-root `node_modules` directory
in place of the upstream developer-machine path; this change is recorded too.

Keep the upstream tags, licence files and notices. A product's human-facing
name is not its Python package name. Reapply/review the recorded patch set when
updating upstream. Do not let `bench update` replace these vendored apps blindly;
source updates are controlled in this monorepo and deployed deliberately.

## Funeral and Mortuary operations

The original `evolve_care` app under `products/funeral/evolve_care` is shared
by the Funeral and Mortuary profiles. Set `evolve_profile` before installing
it, and install it after ERPNext and before branding. The app adds protected
case intake, custody events, supervisor authorization/hold/release, storage
occupancy and transfer for Mortuary, and service scheduling for Funeral.
See [care operations and acceptance](../../docs/CARE_OPERATIONS_ACCEPTANCE.md).
It has not been qualified in a running Frappe site by this change.

## Property scope

`products/property/evolve_property` is original Evolve scaffolding for property
and lease records. It is intentionally not described as a finished rental ERP:
rent schedules, deposit accounting, overlapping-tenancy checks, portals and
collections still require implementation and acceptance.

## Verification and remaining deployment work

Offline checks cover source completeness, declared dependency ranges, first-party
Python/JavaScript syntax, profile mappings, hook references and branding rules.
This environment has Python 3.12 and no configured MariaDB/Redis/Bench runtime;
it cannot execute the pinned Python 3.14 application stack. Live installation,
frontend builds, authentication/permissions, migrations, accounting reconciliation,
clinical workflows, local integrations and backup restore are pending deployment
acceptance. See `verification.json` for the exact checks run.

