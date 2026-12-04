# Evolve Estate

**Product ID:** `evolveestate` · **Catalogue category:** 153 · **Foundation:** Condo core

Property/unit records, service requests, resident contacts, organisation workflows and the upstream core billing/invoice interfaces.

## Imported source and licence

The tracked core source is imported at `c4a8779fdf64da1f835e8957ce2f9a1b46f54b9a` (`release-v5.36.3`). [Exact provenance and file changes](UPSTREAM.json) records the upstream repository, pin, licence hashes and Evolve modifications. Upstream licence: **MIT**. Copyright, licence and notice files remain intact; the Evolve name does not replace their terms.

## Evolve identity

The core navigation uses Evolve Estate logos, including the collapsed menu, and application/company welcome translations use the Evolve name. Internal `condo` packages and identifiers are unchanged.

## Setup

Start from [upstream development instructions](source/docs/develop.md) and [deployment instructions](source/docs/deploy.md). The pinned release requires Node 24, Yarn 4.17, PostgreSQL and Redis.

```sh
cd source
yarn install --immutable
yarn workspace @app/condo build:deps
node bin/prepare -f condo
# Configure the generated apps/condo/.env for your database, URLs, mail and SMS.
yarn workspace @app/condo dev
# Run yarn workspace @app/condo worker in another process.
```

The root repository contains 29 optional gitlinks to separate apps/infrastructure. Their URLs and exact commits are retained in `UPSTREAM.json`, and `.gitmodules` remains intact. They are **not imported or implied to be available**. This includes the separate resident app, pass app, billing connector and several gateways. Core source is complete; those extensions need a separate access/licence/integration review.

## Nigeria-specific work still required

Build NGN service-charge/levy schedules, estate unit numbering, Nigerian bank/payment reconciliation, generator/utilities sharing and security/visitor integrations. Upstream provider-specific banking, mobile, legal and cookie wording must be replaced/configured for the actual operator. No Nigerian payment gateway or separate resident mobile app is delivered by this core import.

## Verification and readiness

Source inventories and original licence hashes were checked. [Validation record](VALIDATION.json) reports executed static checks and unavailable runtime checks. These are imported and branded development foundations. No database migration, end-to-end workflow, payment/hardware connection or production deployment has been executed by this import.
