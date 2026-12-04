# Evolve Grants

**Product ID:** `evolvegrants` · **Catalogue category:** 173 · **Foundation:** Hypha

Configurable grant rounds, application forms, reviewer workflows, decisions and optional post-award project tracking.

## Imported source and licence

The tracked core source is imported at `9a01a55534323d08647db08335ceb664f91e09b3` (`v6.10.0`). [Exact provenance and file changes](UPSTREAM.json) records the upstream repository, pin, licence hashes and Evolve modifications. Upstream licence: **BSD-3-Clause**. Copyright, licence and notice files remain intact; the Evolve name does not replace their terms.

## Evolve identity

Native organisation settings default to Evolve Grants. Browser-title prefix, fallback applicant header and Wagtail administration name use the configured organisation name. Existing operator-uploaded logos remain respected. This same source serves a separately configured Evolve Scholarship instance.

## Setup

Follow [upstream deployment documentation](source/docs) and [README](source/README.md). Supply values from `evolve.env.example` to the process environment, then configure the database, secret key, allowed hosts, email and public site URL. Update the Wagtail Site record for the deployed hostname.

For a local development preview only:

```sh
docker compose -f source/docker/compose.yaml -f compose.evolve.yaml up --build
```

The provided development Compose file uses demonstration database credentials and debug settings. Production configuration is documented under `source/docker/prod` and the upstream deployment guide. Keep Grants and Scholarship databases, file storage and reviewer permissions separated.

## Nigeria-specific work still required

Configure NGN budgets, award letters, donor reports and milestones. Nigerian bank disbursement/reconciliation integrations are separate work; Hypha is not a payment processor.

## Verification and readiness

Source inventories and original licence hashes were checked. [Validation record](VALIDATION.json) reports executed static checks and unavailable runtime checks. These are imported and branded development foundations. No database migration, end-to-end workflow, payment/hardware connection or production deployment has been executed by this import.
