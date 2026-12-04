# Evolve Restaurant

Evolve Restaurant packages the complete Odoo **Community 20.0** source in `core/` and an original, installable `evolve_restaurant` addon in `addons/`. The imported commit is pinned in `UPSTREAM.json`. Upstream source is preserved; Evolve presentation lives in the addon.

The addon installs the public Community POS, restaurant, stock and purchasing modules. It does not include Odoo Enterprise or third-party paid modules.

## Run locally

Prerequisites: Docker Engine with Compose v2. Allow several gigabytes for the full source/image and at least 4 GB RAM for a comfortable local evaluation. The source requires Python 3.12–3.14 and PostgreSQL 16 or newer; the supplied runtime uses the matching official Odoo 20 image and PostgreSQL 17.

```sh
cd products/restaurant
cp .env.example .env
# Edit .env: set three independent random passwords of at least 20 characters,
# and set EVOLVE_ADMIN_EMAIL to your administrator's address.
docker compose build
docker compose up -d db
docker compose --profile setup run --rm initialize
docker compose up -d app
```

Open `http://localhost:8086` and sign in with the credentials you set. Initialization creates `evolve_restaurant`, installs the actual addon and replaces the initial admin credential before the HTTP service is started. Passwords are read from the environment and are not printed. Do not run the initializer as a routine restart command: rerunning it deliberately resets the administrator to the configured setup credentials. Normal restarts use `docker compose up -d app`.

The container starts `/opt/evolve/odoo/odoo-bin` from the imported source. The official image supplies system dependencies and PDF tooling; it does not replace the source with a remote product. The generated private config supplies both the core and Evolve addons paths. PostgreSQL and attachments have independent persistent volumes.

### Install the addon in an existing compatible Community installation

Add this repository's `addons/` directory to `addons_path`, update the Apps list and install **Evolve Restaurant**, or use:

```sh
python3 core/odoo-bin --config=/path/to/odoo.conf --database=your_database --init=evolve_restaurant --stop-after-init
```

Use this addon only with the pinned compatible 20.0 source family. Back up first when applying it to an existing installation. Unrelated customer company names and transaction records are not rewritten.

## Runtime branding

- The POS application menu is **Evolve Restaurant** and uses the original Evolve icon.
- The sign-in page displays the Evolve Restaurant wordmark.
- Backend browser titles retain the active action plus the Evolve Restaurant product name through the upstream title service.
- The POS page title, favicon and navigation wordmark use Evolve Restaurant.
- Login, backend and POS controls use the Evolve green palette.

Branding is wired through Odoo view inheritance and declared asset bundles. It is not a standalone mockup. Upstream copyright, source comments, licence files and Odoo attribution remain intact. Internal module names and APIs remain upstream-compatible.

## Configure the restaurant

After sign-in, open Evolve Restaurant, create the restaurant POS configuration, configure floors/tables, payment methods, product categories, taxes, printers and staff permissions. Create real products and opening stock before transacting. The initial database is created without demo data.

Community restaurant features include bill splitting and kitchen order printing. Do not assume Enterprise preparation screens, proprietary hardware integrations or third-party modules are included. Recipe-level ingredient deduction, wastage, preparation batches, returns, offline reconciliation and restaurant-to-hotel-folio integration require a separately validated workflow and may need additional development.

## Deployment and licensing

The service binds to localhost by default. For production, use HTTPS, configure the trusted reverse proxy, set `EVOLVE_PROXY_MODE` appropriately and back up database/filestore together. The database manager is disabled in the runtime config. `.env` and runtime credentials are not committed. Pin runtime image digests and complete application/security acceptance testing before a customer rollout.

The Community core and this addon are LGPL-3.0; individual upstream addon files retain their own licence declarations. All upstream source and notices are included. Evolve is the brand of this distribution/customization. This directory does not grant rights to Odoo Enterprise code or third-party paid modules.

## Verification

```sh
python3 tests/test_branding_contract.py
```

This validates addon dependencies and assets, checks every inherited XML target against the pinned upstream templates, verifies the actual POS template target, compiles the original setup Python and validates deployment configuration. The full PostgreSQL application, browser session and hardware/POS workflows were not executed in the import workspace. A mandatory pilot should initialize a clean database and complete one table order, split bill, receipt, stock posting and cash-session closing with representative hardware.
