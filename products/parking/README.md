# Evolve Parking

**Product ID:** `evolveparking` · **Catalogue category:** 167 · **Foundation:** ParkHub PHP + active Astro frontend

Parking lot/space records, bookings, administration and the upstream active web frontend. Hardware/payment paths must be tested separately.

## Imported source and licence

The tracked core source is imported at `959981dfc6e6feee16a5b2bd331006d6ff2d97c8` (`v5.1.0`). [Exact provenance and file changes](UPSTREAM.json) records the upstream repository, pin, licence hashes and Evolve modifications. Upstream licence: **MIT**. Copyright, licence and notice files remain intact; the Evolve name does not replace their terms.

## Evolve identity

The active `parkhub-web` application has Evolve Parking login, navigation, v5 sidebars, browser/PWA names, favicon and translated product strings. Default primary button colours use Evolve green. Laravel APP_NAME and the source Compose service are branded. The older `resources/js` mirror remains upstream reference code and is not the frontend built by the pinned Dockerfile or npm build command.

## Setup

Follow [upstream README](source/README.md) and [development guide](source/DEVELOPMENT.md). The source Dockerfile builds `parkhub-web` and Laravel. Configure source/.env, database/admin secrets and HTTPS, then build from source:

```sh
cd source
# Create/configure .env following upstream documentation; keep it out of Git.
docker compose up --build -d
```

For frontend development use `source/parkhub-web` with Node >=22.12 and its lockfile. Do not follow the stale root Vite config targeting a missing resources/js/index.html; the root `npm run build` delegates to parkhub-web. Run the upstream `make ci` gate in a provisioned PHP/Composer/Node environment before production release.

## Nigeria-specific work still required

NGN payments, cash/transfer shift reconciliation, Nigerian plate formats, barrier/ANPR hardware, offline exit approval and device integration require engineering and acceptance. Replace German/EU operator legal templates. No compliance certification or hardware installation is implied.

## Verification and readiness

Source inventories and original licence hashes were checked. [Validation record](VALIDATION.json) reports executed static checks and unavailable runtime checks. These are imported and branded development foundations. No database migration, end-to-end workflow, payment/hardware connection or production deployment has been executed by this import.
