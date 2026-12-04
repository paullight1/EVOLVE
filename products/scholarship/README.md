# Evolve Scholarship

**Product ID:** `evolvescholarship` · **Catalogue category:** 176 · **Foundation:** Hypha shared with Evolve Grants

Scholarship applications, custom eligibility questions, review panels and award decisions configured on the shared grant-management engine.

## Imported source and licence

The tracked core source is imported at `9a01a55534323d08647db08335ceb664f91e09b3` (`v6.10.0`). [Exact provenance and file changes](../grants/UPSTREAM.json) records the upstream repository, pin, licence hashes and Evolve modifications. Upstream licence: **BSD-3-Clause**. Copyright, licence and notice files remain intact; the Evolve name does not replace their terms.

## Evolve identity

The Evolve Scholarship environment profile selects its own header, browser title and Wagtail administration name from the shared modified Hypha source. Separate product logos are provided. It is a distinct deployment profile, not a duplicate source tree.

## Setup

Use `../grants/source/` and [the Grants setup guide](../grants/README.md). Set process environment from this directory's `evolve.env.example`, use a separate database/media directory and configure Wagtail forms/rounds for scholarship applications. The Compose override selects the Scholarship identity:

```sh
# From products/scholarship (local development only):
docker compose -f ../grants/source/docker/compose.yaml -f compose.evolve.yaml up --build
```

Before running this alongside Grants on one host, change the upstream fixed container names and published port; the development base file otherwise conflicts. Production deployment isolation and access controls must be configured independently.

## Nigeria-specific work still required

Academic institution verification, CGPA rules, renewals, academic progress, sponsor allocation and school-fee disbursement/receipts remain custom workflow development. Application review alone is not the full scholarship lifecycle.

## Verification and readiness

Source inventories and original licence hashes were checked. [Validation record](VALIDATION.json) reports executed static checks and unavailable runtime checks. These are imported and branded development foundations. No database migration, end-to-end workflow, payment/hardware connection or production deployment has been executed by this import.
