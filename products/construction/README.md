# Evolve Construction

**Product ID:** `evolveconstruction` · **Catalogue category:** 162 · **Foundation:** OpenProject Community

Project plans, work packages, tasks, time/cost tracking, documents and collaboration for construction teams.

## Imported source and licence

The tracked core source is imported at `2add9473da1dd55f867a39ae3e92d1ea0db1ab6c` (`v18.0.1`). [Exact provenance and file changes](UPSTREAM.json) records the upstream repository, pin, licence hashes and Evolve modifications. Upstream licence: **GPL-3.0**. Copyright, licence and notice files remain intact; the Evolve name does not replace their terms.

## Evolve identity

The Community application-title setting defaults to Evolve Construction, affecting browser titles, sign-in text and other title-driven UI. `evolve.env.example` supplies the supported OPENPROJECT_APP__TITLE setting. The upstream OpenProject logo/attribution and Enterprise feature gates remain intact. This is a co-branded Community build; paid custom-theme features have not been unlocked.

## Setup

Use [upstream README and linked installation instructions](source/README.md) to build/run the pinned source. The checked-in root `source/docker-compose.yml` is a development environment with explicit external gateway and LOCAL_DEV_CHECK requirements; it is not a one-command production stack. Set the deployment environment values from `evolve.env.example` along with your database, host and secret configuration. A prebuilt upstream Community image can use the supported title environment setting but does not contain local source modifications.

## Nigeria-specific work still required

Site diaries, photo evidence, BOQ variations, subcontractor certificates and retention, Nigerian materials/labour rates, NGN estimates and petty cash need qualification or additional modules. A full construction ERP is not claimed.

## Verification and readiness

Source inventories and original licence hashes were checked. [Validation record](VALIDATION.json) reports executed static checks and unavailable runtime checks. These are imported and branded development foundations. No database migration, end-to-end workflow, payment/hardware connection or production deployment has been executed by this import.
