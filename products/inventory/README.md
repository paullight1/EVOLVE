# Evolve Inventory

Evolve Inventory pairs a Django stock API and React web client with a Flutter warehouse app. Sign into the web client under `/web/`. On first launch, add your server profile in the mobile app using the same base URL. A physical device needs a URL reachable from its own network.

| Source | Release | Commit | License |
| --- | --- | --- | --- |
| [InvenTree server and web UI](https://github.com/inventree/InvenTree/tree/af1677776f54cf1dc60cf16d7d32951c1e26ecc2) | 1.7.5 | `af1677776f54cf1dc60cf16d7d32951c1e26ecc2` | [MIT](server/LICENSE) |
| [InvenTree mobile app](https://github.com/inventree/inventree-app/tree/7c0d68462eec322246f9b1ec16311438c394a669) | 1.1.0+129 | `7c0d68462eec322246f9b1ec16311438c394a669` | [MIT](mobile/LICENSE) |

The server advertises API 570. The app requires API 314 or newer. Existing deployments retain their configured instance name. Fresh instances use Evolve Inventory. The native application identifier is `com.evolvelabx.inventory`. Managed Android scanners use the Evolve Inventory DataWedge profile and `com.evolvelabx.inventory.SCAN` intent.

## Warehouse workflows

- Scan an item with a camera or the upstream hardware scanner integration. Camera scanning prompts the operator to isolate one label if several are visible. Single-scan mode pauses after processing until the operator taps to resume.
- Open an editable stock item to count it or transfer it. The count form shows the recorded amount beside the counted quantity. The web form also shows the difference before submission. Serialized items retain the upstream adjustment restrictions.
- Choose a destination and enter the amount to move. The web table identifies each source location, and mobile scanner prompts identify the item or destination. The mobile adjustment client preserves zero counts and fractional transfer amounts.

## Run the server and web client locally

Run these commands from this directory with Python 3.12, Node 24 and Yarn Classic 1.22.22. Django and WeasyPrint require system libraries including Pango. Paths below keep development data outside the imported sources.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r server/src/backend/requirements.txt

(cd server/src/frontend && yarn install --frozen-lockfile && yarn compile && yarn build)

export INVENTREE_SITE_URL=http://localhost:8000
export INVENTREE_DEBUG=True
export INVENTREE_DB_ENGINE=django.db.backends.sqlite3
export INVENTREE_DB_NAME="$PWD/.local/db.sqlite3"
export INVENTREE_CONFIG_FILE="$PWD/.local/config.yaml"
export INVENTREE_STATIC_ROOT="$PWD/.local/static"
export INVENTREE_MEDIA_ROOT="$PWD/.local/media"
export INVENTREE_BACKUP_DIR="$PWD/.local/backup"
export INVENTREE_SECRET_KEY_FILE="$PWD/.local/secret_key.txt"
mkdir -p .local

python server/src/backend/InvenTree/manage.py migrate --noinput
python server/src/backend/InvenTree/manage.py collectstatic --noinput
python server/src/backend/InvenTree/manage.py createsuperuser
python server/src/backend/InvenTree/manage.py runserver localhost:8000
```

The web build writes the bundle to `server/src/backend/InvenTree/web/static/web`. A web artifact containing a top-level `web/` directory can be extracted to `server/src/backend/InvenTree/web/static/` before running `collectstatic`. The Django API supplies the business data and authentication. Run `python server/src/backend/InvenTree/manage.py qcluster` in a second shell with the same environment for queued jobs.

## Build the Android app

Use Flutter 3.41.6 (Dart 3.11.4), Java 17, Android platform 36 and NDK 28.2.13676358. Run the following from this directory.

```bash
cd mobile
python3 lib/l10n/collect_translations.py
flutter pub get --enforce-lockfile
flutter build apk --debug
flutter test --no-pub test/auth_flow_test.dart
```

The debug APK is written to `mobile/build/app/outputs/flutter-apk/app-debug.apk`. For iOS, use the upstream [build instructions](mobile/BUILDING.md) on macOS and configure the signing team for your deployment. The five new warehouse prompts use English fallback where a translation is pending.

## Verification

A clean SQLite database migrated successfully. Five Django tests passed for instance naming, settings, stock counts, transfers and insufficient stock. An authenticated API smoke test scanned an item barcode, counted 12 units down to 8, then transferred 2.5 units. Database reads confirmed 5.5 at the source and 2.5 at the destination. The production React build passed TypeScript compilation and bundled 9,340 modules. In Chromium, the branded web client resolved a scanned barcode to the matching stock item, displayed the live count difference of −4 and submitted the count and partial transfer against Django. A second database read confirmed 5.5 at Receiving bay and 2.5 at Packing shelf. Flutter resolved the locked packages and compiled the app's debug asset bundle. Static analysis found no issues. All 62 authentication and request tests passed, including the zero-count and partial-transfer regression. All 41 scanner codec, scanner history and wedge-input tests passed. Android APK assembly and its retry stopped when Maven Central and Google Maven returned HTTP 503 for pinned Kotlin and Android build dependencies. Device-camera, hardware scanner and iOS checks require their respective hardware.
