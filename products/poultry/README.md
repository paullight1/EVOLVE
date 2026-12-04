# Evolve Poultry

Evolve Poultry adapts **Cluckwork v1.2.1** for layer and egg-farm management. Full tracked application source is in [`source/`](source); the upstream MIT licence and notices are retained. Exact commit and import inventory are in [`source/UPSTREAM.json`](source/UPSTREAM.json).

## Branding delivered

The login title, application fallback name, page-title suffix in English/Spanish/Tagalog, browser title, favicon, installation icons and PWA name use Evolve Poultry. The default brand fills use Evolve green. A farm's configured name, logo and palette still override the application defaults. Internal API/header names, tenant identifiers and authentication issuer strings remain unchanged, preserving compatibility. Upstream names remain in historical documentation and security/help explanations.

## Run and configure

Follow [`source/CONTRIBUTING.md`](source/CONTRIBUTING.md) and the upstream first-admin provisioning runbook. This revision requires **.NET 10, Node 26+, PostgreSQL and Docker**. Build the imported source to include Evolve changes; an upstream prebuilt image will not contain them. Create your own database and signing credentials using the upstream setup procedure. Configure each farm's currency, units, logo and account settings before recording transactions.

Nigeria work remaining: 30-egg crate conventions, local grades, feed bag/kg costs, NGN distributor balances and local operations acceptance. Full broiler/hatchery/breeder ERP workflows are not supplied by this layer-farm foundation.

## Verification

Upstream tracked-path and licence inventory, image sizes, static identity replacements and SVG/XML/JSON checks passed. Existing FarmBrand/AppLayout expectations were adjusted for the new fallback identity. Native .NET, Node 26, database and browser tests were **not run**; this environment has Node 24 and no .NET SDK. No production deployment was performed.
