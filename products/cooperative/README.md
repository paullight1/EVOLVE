# Evolve Cooperative

Member administration, groups, savings, loans and accounts built on Apache Fineract and Mifos Web App. Product ID: `evolvecooperative`.

| Component | Imported version | Source | Licence |
| --- | --- | --- | --- |
| Financial backend | Fineract 1.14.0 | [server](server) · [upstream](https://github.com/apache/fineract/tree/1.14.0) | [Apache-2.0 and notices](server/LICENSE_SOURCE) |
| Web workspace | v1.0.0-fineract1.14 | [web](web) · [upstream](https://github.com/openMF/web-app/tree/v1.0.0-fineract1.14) | [MPL-2.0](web/LICENSE) |

Both complete source snapshots are present, with exact commit IDs and licence hashes in their `UPSTREAM.json` files. The Mifos release explicitly targets Fineract 1.14.0. This compatible pair was chosen deliberately; the newer Fineract 1.16.1 identified in the research needs a separate compatibility and upgrade qualification before deployment. This import has no live financial data or deployed service.

## Evolve identity

The web app uses **Evolve Cooperative** in its login, browser title, navigation, translated application name and installable web-app manifest. It includes an original logo/icon and the Evolve green theme. Customer logo overrides remain available through `TENANT_LOGO_URL`. Original upstream attribution, source links and licences remain visible or included. [Exact changes](EVOLVE_CHANGES.md).

## Build the web app

Use Node 24 and npm from this directory:

```sh
cd web
CYPRESS_INSTALL_BINARY=0 PUPPETEER_SKIP_DOWNLOAD=1 HUSKY=0 npm ci --ignore-scripts --no-audit --no-fund
npm run build
```

The production output is `web/dist/web-app/browser`. Serve it from the application's root path, and reverse-proxy `/fineract-provider` on that same origin to your backend. The default server list no longer points to public demonstration systems. Runtime configuration lives in `web/src/assets/env.js`; Docker uses `env.template.js` and the documented environment variables in the original [web README](web/README.md).

The web-only Docker Compose example now requires an explicit `FINERACT_API_URL` for your backend, binds its UI to localhost and disables server switching. Set the backend's allowed origins for that UI if they use different origins. When switching is disabled, saved browser server selections are ignored. This Compose file does not start the financial backend/database.

To work against a local Fineract instance:

```sh
cd web
npm start
```

Open `http://localhost:4200`. The development proxy targets `https://localhost:8443/fineract-provider`. Set `FINERACT_DEV_URL` to change that target. Its self-signed-certificate setting is for local development; the production reverse proxy must use the deployment's trusted TLS configuration.

Run `node scripts/verify-evolve.cjs` from `web/` to check the installed Angular proxy loader, cached-backend handling, title and web-app icon paths. The constrained-build command used in validation is `NODE_OPTIONS=--max-old-space-size=3072 NG_BUILD_MAX_WORKERS=1 NG_BUILD_PARALLEL_TS=0 GOMAXPROCS=2 npm run build`.

## Backend development

The imported backend requires Java 21 and a supported MariaDB or PostgreSQL version. Follow [the pinned server instructions](server/README.md) for creating the tenants database, applying migrations and starting the application. For source builds, use its Gradle wrapper:

```sh
cd server
./gradlew clean bootJar
```

For the upstream local Docker example, explicitly pin the matching image instead of accepting its `latest` default:

```sh
cd server
IMAGE_NAME=apache/fineract:1.14.0 docker compose up
```

That example has upstream demonstration database credentials and is for disposable local evaluation. Configure independent tenants, credentials and financial products before any real deployment. Backend endpoint names stay `fineract-provider`; renaming them to Evolve would break client compatibility.

## Scope and verification

See the repository [import verification record](../../docs/IMPORT_VALIDATION.md) for executed checks. A frontend build does not validate a transaction ledger. Backend/database startup, savings and loan lifecycles, interest, reversals, permissions, reconciliation and production upgrades still require integration acceptance. Ordinary association dues may be better served by Evolve ERP; this foundation is for cooperative savings and lending workflows.
