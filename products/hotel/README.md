# Evolve Hotel

Evolve Hotel is a branded hotel reservation and property-management foundation built on the complete QloApps v1.8.0 source in `core/`. It includes the upstream booking website, room availability/rates, front desk, guest records and billing features. Provenance and the exact upstream commit are in `UPSTREAM.json`.

## Run locally

Prerequisites: Docker Engine with Compose v2, at least 2 GB free RAM for this pilot, and a browser. The supplied address binds to localhost. Do not expose the initial installer publicly.

```sh
cd products/hotel
cp .env.example .env
# Edit .env: use independent random database passwords and your preferred admin path.
docker compose up --build -d
```

Open `http://localhost:8082/install-dev/`. Use database server `db`, database `evolve_hotel`, database user `evolve_hotel`, and the `EVOLVE_DB_PASSWORD` from your local `.env`. Enter **Evolve Hotel** as the shop/property name for the Evolve demonstration, and create your own strong administrator credentials. Disable demonstration data when configuring a real property.

After the installation completes:

```sh
docker compose exec app php /opt/evolve/bin/configure.php
```

This enables the Evolve presentation module, moves the installer outside the web root, persists an installation lock and renames `admin-dev` to `EVOLVE_ADMIN_PATH`. Sign in at `http://localhost:8082/hotel-admin/` (or your chosen path). The entrypoint reapplies the installer lock and admin path when the container is recreated. Keep the same admin path across restarts. `configure.php` is CLI-only and can safely be run again once installation is complete.

For existing QloApps installations, copy `core/modules/evolvebrand/` into the installation's `modules/`, install **Evolve Hotel** from Modules and Services, then clear the normal template cache. The module does not alter bookings, financial records, database credentials or the property's legal identity.

## Branding that is connected to the application

`core/modules/evolvebrand/` registers actual upstream storefront, back-office and login media hooks. It applies the Evolve green theme, browser-title product suffix, login wordmark/mark, administration header wordmark, storefront header wordmark and SVG favicon. A storefront attribution identifies the QloApps foundation; original attribution and licence material remain in place. Existing property names remain usable in page titles.

The SVGs are original Evolve assets. All changes are additive; upstream PHP classes, booking logic, namespaces and vendor metadata have not been renamed. This keeps upgrades traceable.

## Reception and housekeeping operations

Install the new **Evolve Hotel Operations** module from the authenticated Modules and Services screen (administrator). Open **Hotel Reservation System → Hotel Operations** to review arrival/departure queues and record cleaning and inspection against actual checkout events. See [operations setup, permissions and acceptance](OPERATIONS.md). This first increment records housekeeping tasks; it does not automatically release rooms or alter billing.

## Data and deployment

MariaDB data, QloApps configuration, images, uploads and downloads use separate named volumes. Back up the database **and** these files together. Source code and the branding module come from the Docker image; rebuild it to ship code updates. Never commit `.env` or the generated `config/settings.inc.php`. Put a configured HTTPS reverse proxy in front for a real deployment and set the correct domain in the application.

The image uses PHP 8.3 with the extensions required by this pinned source (including mcrypt as declared by upstream). It runs the imported source, not a remote SaaS or paid plugin. The base images and system packages are not digest-pinned yet; lock them as part of a production release.

## What still needs implementation or acceptance testing

The new original operations module supplies checkout-linked cleaning and inspection tasks. Native room-release integration and other housekeeping/channel-manager functionality may depend on separately licensed modules; those paid modules are not included here. Room inventory is different from kitchen/linen stock. Validate the property's deposit, check-in, refunds, restaurant-to-room charges, checkout and housekeeping-release workflow before selling a combined hotel package. Payment provider credentials, live payments, mail delivery, OTA credentials and real hotel data are not configured.

## Licensing and source availability

QloApps core is OSL-3.0; Webkul and other modules carry their own terms retained in their directories. Evolve's new module is also OSL-3.0. The OSL external-deployment clause applies to covered software made available over a network. Preserve copyright/attribution and provide corresponding covered source as the licence requires. Evolve is the product/customization brand, not a claim of authorship of upstream QloApps or its modules. See `core/LICENSE.md` and the module licences before distributing add-ons.

## Verification

Run the original branding test with its small, isolated test dependency set:

```sh
npm install --prefix tests --ignore-scripts --no-audit --no-fund
node tests/branding.test.cjs
```

The test exercises login, storefront and administration DOM branding, subdirectory paths, title preservation, repeat execution and unchanged upstream attribution; it also parses the new PHP files. Use `php -l core/modules/evolvebrand/evolvebrand.php` and `php -l scripts/configure.php` on a PHP host. Full database installation and live booking/payment flows must be tested in Docker before deployment; they were not executed in the import workspace.
