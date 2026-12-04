# Evolve Delivery

The customer portal, Fleet-Ops dispatch console, Laravel API and Navigator driver app share one Fleetbase installation. Customers can request a pickup or open tracking directly from their dashboard. The assignment dialog shows the order reference and available pickup and drop-off addresses. Drivers see the destination address during the final review, and reopening a finished stop shows the next open stop on their manifest.

## Run the platform

From `products/delivery/core`, run the following on a machine with Docker Compose v2, Git and OpenSSL. The first build downloads the pinned API runtime and builds the Ember console. The installer generates local credentials, starts MySQL, Redis and the socket server, migrates the database and seeds the installation.

```sh
docker compose build application console socket httpd
bash scripts/docker-install.sh
```

Open the dispatcher console at <http://localhost:4200> and create the first organization. The API listens at <http://localhost:8000>. Configure customer access in the Customer Portal settings, then give the customer their portal link. A dispatcher can assign the resulting order in Fleet-Ops. Create a driver and configure a platform token under the console’s platform API token settings to enable driver sign-in. Mail and SMS delivery, commercial maps and production driver services require their own provider settings.

## Build the clients separately

Use Node 22.22.0 and Corepack. The console’s CSS optimizer uses a Node 22 API removed in Node 23. The console installs the two local Ember engines via its lockfile. Other engine dependencies come from the locked npm and Composer releases. The Composer packages for Core API, Fleet-Ops and Customer Portal use this checkout’s PHP sources inside the API image.

```sh
cd core/console
corepack pnpm@11.0.9 install --frozen-lockfile
corepack pnpm@11.0.9 run build --environment production
```

From `products/delivery/driver`, initialize the driver configuration. Set `FLEETBASE_HOST` to your API and `FLEETBASE_PLATFORM_TOKEN` to the instance’s public sign-in token. A physical phone needs a host it can reach. For an Android emulator using an API on its host machine, use `http://10.0.2.2:8000`.

```sh
cp .env.example .env
corepack yarn@3.6.4 install --immutable
corepack yarn@3.6.4 web:build
corepack yarn@3.6.4 test --ci --runInBand --no-watchman --runTestsByPath src/v3/screens/__tests__/RouteScreens.test.tsx
```

Serve each client’s `dist/` separately with SPA fallback to `index.html`. The driver browser app also supports linking to an instance during onboarding. Android and iOS use the same branded v3 source with Yarn’s `android` and `ios` commands. Android requires the Android SDK and a Firebase `android/app/google-services.json` whose package matches `APP_IDENTIFIER` (default `io.evolvelabx.delivery.driver`). Release signing requires your keystore. Configure Maps and the background location provider for your deployment. iOS requires macOS, Xcode, CocoaPods and signing for your bundle identifier. Browsers can send location updates while the page is active. [Native setup](driver/README.md) · [Driver web configuration](driver/docs/web.md)

To compile the Android JavaScript and assets independently of packaging and signing, run this from `driver/`.

```sh
mkdir -p /tmp/evolve-driver/assets
corepack yarn@3.6.4 react-native bundle --platform android --dev false --entry-file index.js --bundle-output /tmp/evolve-driver/index.android.bundle --assets-dest /tmp/evolve-driver/assets
```

Navigator v3.0.1 has 67 TypeScript diagnostics with its immutable dependency lock. The unmodified release reproduced the same diagnostics. The driver web build, route tests and Metro bundle use the project's Babel configuration.

## Verification

The production Ember build included Fleet-Ops and Customer Portal. Chromium rendered the branded console sign-in form and the customer portal and tracking links using an installed-instance onboarding fixture. The built driver web app opened its sign-in options in Chromium. All 42 route tests and 125 socket tests passed. Metro produced an Android JavaScript bundle and 25 assets. Native application packaging and device testing remain outstanding.

The reverse proxy and socket images built successfully. The API Composer manifest and 1,506 PHP files passed validation. The test machine exhausted Docker layer storage while pulling the API runtime, and its registry connection later returned HTTP 503. A migrated database, authenticated pickup, assignment, live tracking and drop-off still require end-to-end verification against a running installation.

## Sources and licensing

| Directory | Upstream release | Commit |
| --- | --- | --- |
| `core/` | [Fleetbase v0.9.0](https://github.com/fleetbase/fleetbase/tree/v0.9.0) | `ba81ed10cc443ecd3d2c60a9474ee1d6be18ac86` |
| `core/packages/core-api/` | [Core API v2.0.6](https://github.com/fleetbase/core-api/tree/v2.0.6) | `6d6f7e8fda45fd5564642c0c5fb583a1ed0ca352` |
| `core/packages/fleetops/` | [Fleet-Ops v0.7.4](https://github.com/fleetbase/fleetops/tree/v0.7.4) | `c689a09402da0011cdb06bf2170034357d09bfdb` |
| `core/packages/customer-portal/` | [Customer Portal v0.1.0](https://github.com/fleetbase/customer-portal/tree/v0.1.0) | `13d0e941197d003d4e894e93f41fdb41a0cd67c7` |
| `driver/` | [Navigator v3.0.1](https://github.com/fleetbase/navigator-app/tree/v3.0.1) | `ba3f1ea1a29c9ce374e43def1bd679872b51ed24` |

Each imported tree retains its upstream AGPL license and notices. The release versions of the three vendored server packages match the core repository’s gitlinks. The API Dockerfile pins the multi-platform upstream 0.9.0 runtime by digest.
