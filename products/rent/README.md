# Evolve Rent

**Product ID:** `evolverent` · **Catalogue category:** 154 · **Foundation:** Online Rental Property Manager (ORPM)

Landlord, property, unit, applicant/tenant, lease, rental history and basic reporting records.

## Imported source and licence

The tracked core source is imported at `20d0209edadc945eb708f5f2c2748ff86f68d3aa` (`v26.13`). [Exact provenance and file changes](UPSTREAM.json) records the upstream repository, pin, licence hashes and Evolve modifications. Upstream licence: **MIT**. Copyright, licence and notice files remain intact; the Evolve name does not replace their terms.

## Evolve identity

The central APP_TITLE is Evolve Rent, which feeds page titles, navigation, manifests and notifications. The shared header loads the Evolve icon and green UI stylesheet. Upstream AppGini identifiers remain intact.

## Setup

Follow [source installation instructions](source/README.md). Serve `source/app/` with PHP and MySQL/MariaDB; open the application to run its setup wizard. Set up a real administrator and database credentials. AppGini itself is proprietary but is not required to run the generated open-source application.

The branded PHP changes are in `app/definitions.php` and `app/header.php`; new assets are in `app/resources/`. Preserve `PREPEND_PATH` handling when deploying under a subdirectory.

## Nigeria-specific work still required

Annual/quarterly/flexible rent terms, separation of deposits and service charges, tenant allocations, automated receipts, reminders and bank-transfer/Paystack/Monnify reconciliation remain product development. This base is property/lease record management; it is not a finished Nigerian rent collection/payment processor.

## Verification and readiness

Source inventories and original licence hashes were checked. [Validation record](VALIDATION.json) reports executed static checks and unavailable runtime checks. These are imported and branded development foundations. No database migration, end-to-end workflow, payment/hardware connection or production deployment has been executed by this import.
