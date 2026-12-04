# Evolve Assets

Evolve Assets imports the complete Snipe-IT 8.8.6 application. It supplies asset assignment/check-in, inventory, accessories, components, consumables, software-license tracking and audit workflows. It is an operational asset register; integration with the organization's accounting system remains a separate task.

## Included source and license

The canonical source is [grokability/snipe-it, tag v8.8.6](https://github.com/grokability/snipe-it/tree/v8.8.6), commit `e808f09364e097d74f851f85cfbb0a925ee3bea6`. The full source is in `core/`, including migrations, translations, tests, Docker support and upstream documentation. The application is AGPL-3.0-or-later; retain `core/LICENSE` and the copyright notices. Dependencies retain their own licenses.

`UPSTREAM.json` records the source pin and `UPSTREAM_FILES.txt` records the 10,208 originally tracked paths. Upstream identifiers remain intact to keep migrations, integrations and future updates compatible.

## Connected Evolve branding

`SITE_NAME` and the application-name fallback now default to **Evolve Assets**. Setup displays an Evolve logo and title, pre-fills the site name and saves Evolve link colors through the existing setup controller. The login page and authenticated navigation use the resulting stored site name. The layouts load Evolve browser/Apple icons, and theme fallbacks use Evolve green. Existing tenant-uploaded names, logos, icons and color settings continue to take precedence.

The branding edits are in application configuration, Blade layouts and the setup form, plus public icon assets. No inventory, permissions, authentication or accounting logic was replaced.

## Local setup with Docker

Prerequisites: Docker Engine and Compose. Run from this directory:

```sh
cp .env.example .env
```

Set unique `DB_PASSWORD` and `MYSQL_ROOT_PASSWORD` values in `.env`. Generate `APP_KEY` locally; for example, this prints a valid key without contacting any service:

```sh
python3 -c 'import base64,secrets; print("base64:"+base64.b64encode(secrets.token_bytes(32)).decode())'
```

Copy the result into `APP_KEY=` in `.env`, and retain it with your deployment secrets. Then:

```sh
docker compose up --build
```

Open `http://localhost:8087` and complete the setup wizard to create the schema and your first administrator. The local source build includes the Evolve templates/assets; the database uses MariaDB 11.4. The Compose volumes retain uploaded files and database data. The supplied port is bound to localhost. `MAIL_MAILER=log` lets setup run without an email provider; configure your own delivery settings before using invitations or alerts.

This Dockerfile is supplied by the pinned upstream and currently installs PHP 8.5 on Ubuntu 26.04. A manual installation can use the upstream supported PHP version range and Composer workflow; follow `core/README.md` and [the upstream installation documentation](https://snipe-it.readme.io/docs/installation). The frontend uses Laravel Mix and includes upstream compiled assets; these branding changes do not require modifying the JavaScript dependency graph.

For an existing Snipe-IT database, use its Branding settings to set the site name/colors or upload Evolve artwork after taking a backup. The import does not silently overwrite stored tenant preferences.

## Validation performed on 4 December 2026

- Verified the source tag/commit, license and tracked-file inventory.
- Reviewed the existing setup request/controller to confirm the site-name and link-color fields are saved by the application.
- Reviewed the Blade configuration references and confirmed the referenced public assets exist.
- Preserved existing uploaded-logo/icon branches and upstream legal notices.

PHP, Composer and Docker are not installed in this execution environment. Consequently, Laravel boot, Blade rendering, Pint, migrations, PHPUnit and container startup were not run. These must be exercised on a PHP/Docker-capable host before launch. No claim of an end-to-end running deployment is made.

## Distribution and upgrades

Provide the corresponding source, including the Evolve changes, to users interacting with a modified deployment as required by the AGPL. Preserve the upstream license and attribution; source rebranding does not convert the application to a proprietary license. Keep deployment secrets in `.env`, which is ignored. Upgrade against the exact source pin recorded in `UPSTREAM.json`, then verify setup, login, asset checkout and audit flows.
