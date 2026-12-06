# Evolve Aquaculture

Evolve Aquaculture shares **farmOS 3.5.12** at [../livestock/source](../livestock/source).
It includes a first-party Drupal module, `evolve_aquaculture`, for native
water/animal-asset-linked fish batch operations. The farmOS upstream files
and Evolve Livestock behavior are unchanged.

## Configure a dedicated site

Use the [Evolve Livestock installation guide](../livestock/README.md) to
install the pinned farmOS distribution on a separate Drupal site/database.
From the Drupal web root, copy the Aquaculture module into a new custom
module directory (do not overwrite an installed module):

```sh
mkdir -p modules/custom
test ! -e modules/custom/evolve_aquaculture
cp -R /absolute/path/to/EVOLVE/products/aquaculture/modules/evolve_aquaculture modules/custom/
vendor/bin/drush en evolve_farm_brand evolve_aquaculture -y
vendor/bin/drush php:script /absolute/path/to/EVOLVE/products/aquaculture/configure.php
vendor/bin/drush cr
```

Adjust the working directory/Drush path for your Composer project layout.
On a fresh site, the module dependencies enable the native Water and Animal
asset types. Use a separate site and database per organization. Enable this
module only on the Aquaculture deployment, not on existing Livestock sites.
Drupal permissions are explicit: grant `view evolve aquaculture` to staff;
grant `record evolve aquaculture` to operators and
`administer evolve aquaculture` to managers. These also require native
farmOS asset view/update permissions for the corresponding actions.

## Operations

Open `/evolve/aquaculture` from the Content administration menu.

- Create native farmOS water and animal assets. Register one fish batch per
  animal asset with species, initial fish count, estimated biomass and
  evidence reference. A pond may contain separate batch assets.
- Configure farm-specific water limits during registration (DO, pH, total
  ammonia nitrogen and temperature); they are fixed for the batch in v0.1.
- Record feed weight and NGN cost, growth samples and estimated live biomass,
  mortality, water measurements and harvest counts/weights/recorded sales value.
- View survival (including harvested fish), apparent feed conversion ratio,
  biomass, feed cost and event history. FCR is feed / (estimated live biomass +
  harvested biomass − opening biomass); unavailable for non-positive gain.
- The ledger rejects negative stock and inconsistent removals; a fresh
  biomass estimate may be required. The batch closes when all fish are
  recorded as removed. Revision checks reject stale/duplicate submissions.
- Water readings display flags against the operator-configured limits; no
  universal species thresholds, sensor connection or remote alert is supplied.

## Limits

Records are stored in the extension's ledger, linked to native farmOS assets.
They do not mutate farmOS inventory, stock logs or accounting. Native
inventory synchronization, batch transfers/splits, water-limit revision,
grading, sales/payment integration, feed-stock purchasing, sensor ingestion,
offline synchronization and correction/retention procedures are future work.
Keep linked assets for audit history; do not delete them while retaining the
ledger. Uninstall removes the module's tables—back up first.

GPL-2.0-or-later; retain farmOS attribution. See
[the live acceptance checklist](../../docs/FIELD_OPERATIONS_ACCEPTANCE.md).
No production deployment, browser verification or live Drupal database
acceptance has been performed.
