# Evolve Visitor

**Product ID:** `evolvevisitor` · **Catalogue category:** 152 · **Foundation:** VisitorPortal

Visitor preregistration, reception check-in/check-out, badge generation, host notifications and role-based administration.

## Imported source and licence

The tracked core source is imported at `21a67d1549aaedf73c3f7694f92b4bc6eaf61acc` (`v0.9.1`). [Exact provenance and file changes](UPSTREAM.json) records the upstream repository, pin, licence hashes and Evolve modifications. Upstream licence: **GPL-3.0-or-later**. Copyright, licence and notice files remain intact; the Evolve name does not replace their terms.

## Evolve identity

The application name, login/navigation logos, badge accent and monitor heading use Evolve Visitor. Branding defaults use the native `config/branding.php`; operators can still override them through environment variables. Example timezone is Africa/Lagos.

## Setup

Use [the source deployment guide](source/docs/deployment.md) for PHP 8.4, MariaDB and Gotenberg requirements. Build from these modified sources to include Evolve logos; an upstream published image does not contain this branding.

For the container route, from this product directory:

```sh
cp source/backend/.env.production.example source/.env
# Edit source/.env with APP_KEY, database and SMTP credentials, public HTTPS URL,
# Evolve values from evolve.env.example, and VISITORPORTAL_IMAGE=evolve/visitor:0.9.1.
docker compose --env-file source/.env -f source/docker-compose.prod.yml -f compose.evolve.yaml build app
docker compose --env-file source/.env -f source/docker-compose.prod.yml -f compose.evolve.yaml up -d
docker compose --env-file source/.env -f source/docker-compose.prod.yml -f compose.evolve.yaml exec app php artisan visitorportal:install
docker compose --env-file source/.env -f source/docker-compose.prod.yml -f compose.evolve.yaml exec app php artisan visitorportal:create-admin
```

Compose resolves the override build context relative to the first file (`source/`), so it builds this imported source.

## Nigeria-specific work still required

Nigerian phone validation, WhatsApp/SMS delivery, estate resident approvals, QR/one-time gate passes and outage recovery require integration. Self-check-in is not included. Use separate instances for separate legal organisations until audited tenancy is implemented.

## Verification and readiness

Source inventories and original licence hashes were checked. [Validation record](VALIDATION.json) reports executed static checks and unavailable runtime checks. These are imported and branded development foundations. No database migration, end-to-end workflow, payment/hardware connection or production deployment has been executed by this import.
