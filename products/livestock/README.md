# Evolve Livestock

Evolve Livestock uses the **farmOS 3.5.12** stable source in [`source/`](source), under GPL-2.0-or-later. It supports animal, herd, movement, health and general farm records. Source provenance and licences remain in [`source/UPSTREAM.json`](source/UPSTREAM.json).

## Branding delivered

The included `evolve_farm_brand` Drupal module sets the site name, Evolve logo/favicon, Gin theme accent and Africa/Lagos timezone when enabled. It retains farmOS attribution and all internal module names. The same source is reused by [Evolve Aquaculture](../aquaculture/README.md), with a separate site/database per deployment.

## Install

Use the pinned farmOS source with the upstream Drupal/Composer deployment procedure; this repository imports the farmOS distribution source, not installed Composer dependencies. Place it in the deployment's farm profile location. After installing farmOS, enable the bundled module from your Drupal root:

```sh
vendor/bin/drush en evolve_farm_brand -y
vendor/bin/drush cr
```

If importing into an existing site, review the module's `.install` file before enabling: it applies the Evolve site/theme identity and Nigeria timezone/country defaults. Customer accounts and existing records are untouched by the branding module.

Nigeria work remaining: local species/breed catalogues, feed/veterinary costs, farmer-friendly data entry, growth and mortality dashboards, NGN sales and resilient offline capture. No mobile offline guarantee or accounting integration is implied.

## Verification

The complete tracked source, licence hash, module metadata and resolved logo paths were checked statically. Drupal, Composer, database installation and animal workflows were not executed. See [`VALIDATION.json`](VALIDATION.json).
