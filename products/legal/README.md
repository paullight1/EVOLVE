# Evolve Legal

**Product ID:** `evolvelegal` · **Catalogue category:** 172 · **Foundation:** LexNebulis

Web-based client/matter, document, calendar, billing, portal and practice-management foundation.

## Imported source and licence

The tracked core source is imported at `a142092f048b5655bf1fe33bd7db377a64e59090` (`v1.1.0`). [Exact provenance and file changes](UPSTREAM.json) records the upstream repository, pin, licence hashes and Evolve modifications. Upstream licence: **Apache-2.0**. Copyright, licence and notice files remain intact; the Evolve name does not replace their terms.

## Evolve identity

Login, application navigation, client portal and browser titles use Evolve Legal. The API application display name and WebAuthn relying-party display name use Evolve Legal. Mantine uses the Evolve green palette and a new favicon. API/header names, existing MFA issuer identifiers and audit protocol identifiers remain stable.

## Setup

Use [upstream README](source/README.md). The included Compose stack builds this frontend/backend and requires PostgreSQL, Redis, object storage, initial admin credentials, encryption keys and configured nginx/TLS. Copy the upstream environment example and add values from `evolve.env.example`; never use example secrets for a real deployment.

```sh
cd source
# Configure .env and nginx/TLS using the upstream instructions.
docker compose build
docker compose up -d
```

This is the smaller English-language web alternative selected for Evolve; j-lawyer's separate German desktop stack is not imported here.

## Nigeria-specific work still required

Nigerian court names, pleadings/templates, case numbering, NGN billing, trust-account handling and court deadline calendars require local adaptation and validation. Upstream US-centric legal/financial integrations must not be assumed valid for Nigeria.

## Verification and readiness

Source inventories and original licence hashes were checked. [Validation record](VALIDATION.json) reports executed static checks and unavailable runtime checks. These are imported and branded development foundations. No database migration, end-to-end workflow, payment/hardware connection or production deployment has been executed by this import.
