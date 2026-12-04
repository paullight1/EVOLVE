# Evolve Aquaculture

Evolve Aquaculture shares the **farmOS 3.5.12** source at [`../livestock/source/`](../livestock/source). It has an Evolve Aquaculture logo and site identity, with native water assets, animal/batch records, quantity measurements and farm logs as the starting point. A mature dedicated fish-farm application was not verified during research.

## Configure a separate site

Follow [Evolve Livestock installation](../livestock/README.md), then apply the Aquaculture profile from the Drupal root:

```sh
vendor/bin/drush en evolve_farm_brand -y
vendor/bin/drush php:script /absolute/path/to/EVOLVE/products/aquaculture/configure.php
vendor/bin/drush cr
```

The script changes the site name and Gin logo to Evolve Aquaculture. Use a separate database/site for each customer; sharing source does not provide shared authorisation or tenant isolation automatically.

## Development required

Catfish/tilapia batch screens, stocking/grading, feed-conversion calculations, mortality/biomass reports, dissolved oxygen/pH/ammonia alerts, harvest sales, feed cost accounting and offline-entry synchronisation require implementation. The cloned farmOS assets/logs are the foundation for this work. Evolve branding does not add those domain workflows.

GPL-2.0-or-later terms and farmOS attribution apply. Static profile, logo-path and source-reference checks passed; no live Drupal deployment or aquaculture acceptance testing was performed.
