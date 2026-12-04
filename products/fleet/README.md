# Evolve Fleet

Evolve Fleet imports the complete Traccar 6.18.1 server and its exact matching React web application. It is a foundation for vehicle location, device management, trips, geofences, events and tracking reports. Fleet maintenance procurement, dispatch billing and transport accounting need separate modules or integrations.

## Included source

| Component | Upstream reference | Commit | License |
| --- | --- | --- | --- |
| `server/` | [traccar/traccar v6.18.1](https://github.com/traccar/traccar/tree/v6.18.1) | `2129b16ddc61affe39c923c2918a968ff0c11726` | Apache-2.0, `server/LICENSE.txt` |
| `web/` | [traccar/traccar-web v6.18.1](https://github.com/traccar/traccar-web/tree/v6.18.1) | `df09832aafc57b70828acb9973c9b09cd486c850` | Apache-2.0, `web/LICENSE.txt` |

The server's original web submodule points to this same web commit. This import replaces that gitlink with the relative symlink `server/traccar-web -> ../web`; the sources are ordinary files in EVOLVE. `UPSTREAM.json` records the pins and `UPSTREAM_FILES.txt` records the original tracked file paths, including upstream files that an inherited ignore rule might hide. No nested Git repository is required.

## Connected Evolve branding

The backend HTML/manifest filter defaults to **Evolve Fleet**, the description uses the Evolve product name, and the default primary color is `#087443`. The web UI uses Evolve logo artwork, regenerated browser/PWA icons and green light/dark themes. TOTP enrollment defaults to the Evolve Fleet issuer. Existing administrative overrides for title, colors and tenant branding remain available. Backend package names, protocol identifiers and upstream copyright notices are retained.

## Run locally with Docker

From this directory, with Docker Engine and Compose installed:

```sh
docker compose up --build
```

Open `http://localhost:8086`. Complete the first-user registration before making the service reachable elsewhere. The supplied source build uses Node 24 and Java 21, includes the compiled web app and runs the server against a persistent evaluation H2 database. Local OsmAnd HTTP ingestion is configured on port 5055; add a matching device identifier in the UI before sending positions.

The Compose ports are bound to localhost. To receive real vehicle trackers, publish only their required protocol ports and configure those protocols in the application's administration settings. Choose a supported production SQL database and update `deployment/traccar.xml` before a production rollout. The volumes retain tracking data, logs and media.

## Source development

Prerequisites: Java 21, Node 24, npm and network access to the dependencies pinned by the upstream builds.

```sh
cd web
npm ci
npm run generate-pwa-assets
npm run build
cd ../server
./gradlew assemble
java -jar target/tracker-server.jar debug.xml
```

The last command uses the upstream development configuration, adjusted to the sibling `web/build` path. It is for local development; production uses `deployment/traccar.xml`. For hot-reloading the UI, run `npm start` in `web/` while the backend runs on port 8082. The Vite proxy forwards API requests to that backend.

## Validation performed on 4 December 2026

- Installed all pinned web dependencies with `npm ci --ignore-scripts --no-audit --no-fund`.
- Generated the Evolve PNG/ICO PWA assets successfully.
- Built the production web bundle successfully with Node 24.22.3 and a 2 GB heap cap. Vite reported its existing large-chunk warning; build output is ignored rather than vendored.
- Focused ESLint passed for the changed theme and TOTP component.
- Reviewed the backend title substitutions, sibling web path and runtime configuration wiring.
- A Java build was attempted, but the Gradle wrapper could not download through this environment's Java network route (`Network is unreachable`). The Java build and Docker startup have not been validated here. Docker is not installed in this environment.

No live device ingestion, login, database migration, push notification or end-to-end tracking session was tested. This is an imported and branded application foundation, not a commissioned production fleet service.

## License and maintenance

Keep both Apache licenses and the upstream copyright/notice files when redistributing. This is an Evolve adaptation of Traccar; it does not claim upstream authorship or endorsement. Upgrades should compare the pinned upstream releases against the explicit Evolve branding changes, then rebuild icons and the frontend. The source package and dependency identifiers intentionally remain compatible with upstream.
