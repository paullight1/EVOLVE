# Evolve Lab

Evolve Lab adapts **OpenELIS Global 3.3.0** as a clinical/public-health laboratory information system. The main application source, licence and precise upstream commit are in [`source/`](source) and [`source/UPSTREAM.json`](source/UPSTREAM.json). The core is MPL-2.0; independently imported components retain their own licences.

## Branding delivered

The browser/PWA identity and fallback login/header logos use Evolve Lab. The upstream Site Branding interface still controls customer-specific logos and colours. [`branding/site-branding.json`](branding/site-branding.json) supplies the actual supported colour fields (`headerColor`, `primaryColor`, `secondaryColor`, `colorMode`, `useHeaderLogoForLogin`). Apply these through the application's administrator Site Branding settings after installation. The new fallback logo does not overwrite a site's stored custom branding. About/legal content remains intact.

## Install and qualify

Follow the pinned [`source/README.md`](source/README.md), configure `.env` and build the imported frontend/backend to include Evolve changes. A stock upstream image does not include this branding. The stack requires Java 21, Maven, Node, PostgreSQL and Docker services. Set the facility name/banner in System Configuration and complete test-catalogue, analyser, reference-range, approval, result-reporting and backup qualification with the laboratory team.

Nigeria adaptation still includes NGN billing, facility-specific prices, local reporting interfaces, notification providers and validated LAN/resilience operation. This import does not establish clinical or regulatory acceptance.

## Submodule licensing boundary

Three upstream components were expanded: `tools/code-qa` (MIT), `tools/openelis-analyzer-bridge` (MPL-2.0), and legacy `tools/Liquibase-Outdated` (MPL-1.1 headers retained).

**Not vendored:** `dataexport`, `tools/Password-Migrator`, and `tools/analyzer-mock-server`. Their pinned revisions had no explicit licence file/source licence header verified. Each contains an `EVOLVE_IMPORT_STATUS.json` reference with upstream URL and SHA. Resolve licensing before copying their source. Data-export packages are referenced by the main Maven POM, so dependency availability/licensing must be checked before a full build; the bundled source should not be represented as a fully self-contained build.

SENAITE remains an alternative for industrial/environmental/food/water laboratories; it was not imported in this clinical Lab product.

## Verification

Source inventories, licence hashes, JSON/SVG, exact frontend identity substitutions and unsafe-symlink checks passed. Native frontend/backend builds, database migrations, analyser workflows and clinical result validation were not run. No production deployment was performed.
