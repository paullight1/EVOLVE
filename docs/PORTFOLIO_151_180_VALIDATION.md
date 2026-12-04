# Evolve products 151–180 — import and branding verification

Research and implementation date: **4 December 2026**.

## Delivered scope

The EVOLVE catalogue now contains the earlier twenty requested offerings, these **thirty additional categories**, and the existing Inventory and Marketplace companions. The thirty new names follow the same convention: product IDs such as `evolveestate` and display names such as **Evolve Estate**.

The new batch contains **23 pinned source component records** and **70,231 original tracked upstream file paths**. Three of those component records expand licensed OpenELIS submodules. Shared ERPNext/HRMS, farmOS and Hypha source is imported once and referenced by the appropriate product profiles. Each new source retains its original licence and notice files with recorded SHA-256 hashes. Evolve names change presentation, settings and assets; internal namespaces and licence ownership remain upstream-compatible.

The catalogue records every category, its source mapping, guide and brand metadata. Source pins, file inventories and component provenance are under `catalog/` and each component’s `UPSTREAM.json`.

## Checks performed

- The new import catalogue check verified all thirty category IDs, product/profile identities, guides, source references, 23 exact source commits, licence hashes and 70,231 original file paths.
- Shared Frappe branding contracts cover the original twelve profiles and thirteen new profiles, site-specific identity, preserved application IDs, website boot data, and supported setting fields.
- Standalone Visitor, Estate, Rent, Construction, Parking, Legal and Grants/Scholarship changes were checked with parsers appropriate to their changed JS/TS/PHP/JSON/Python/XML/SVG files. Detailed outcomes are in each product’s `VALIDATION.json`.
- OpenG2P’s changed theme templates, logos and JavaScript were parsed; CiviCRM branding uses an external native extension while its core source remains unchanged. Frappe extension and application attachment code received Python syntax/contract checks.
- Agriculture, clinical laboratory, queue, terminal and billboard branding changes have their own validation record in `products/poultry/VALIDATION.json` and related product guides.
- The publication job repeats the complete catalogue check and requires the reconstructed repository tree to exactly match the reviewed tree before it can push the new feature branch. This checks transport/reconstruction consistency rather than application runtime correctness.

The upstream Parking `make ci` target was attempted but its standalone Git-root assumption is incompatible with this vendored monorepo layout. That command was not reported as passing. Parsing the affected application files is a narrower completed check.

## Work still required

**Custom vertical workflows:** Funeral and Mortuary use branded ERP foundations because no suitable complete open-source product was selected. Waste, Aquaculture, Guard, Water, Franchise and Scholarship need the category-specific workflows and integrations identified in their READMEs. Their import does not imply those gaps have already been implemented.

**External components:** Condo core contains references to 29 separate extensions/infrastructure repositories. Those components are not imported. OpenELIS dataexport, Password-Migrator and analyzer-mock-server were left as recorded external references because a licence grant could not be verified at their pinned revisions. The main application and licensed included components are retained. Check the corresponding `UPSTREAM.json` files before enabling features that depend on them.

**Runtime and dependencies:** No running database, full installation, migration, complete frontend/backend build matrix or end-to-end business acceptance was executed for all thirty products. OpenG2P requires a separate Odoo 17 distribution and its dependencies; the existing Restaurant Odoo 20 source is not a compatible substitute. OpenMRS queue components require a compatible full OpenMRS distribution. Lulan supplies a terminal/transport API foundation and still needs an operator UI and local operational integrations.

**Nigeria adaptation:** Configure NGN, Africa/Lagos, local phone/address handling and operator-specific tax settings where applicable. Paystack/Flutterwave/bank reconciliation, notifications, device integrations, offline operation and regulatory processes remain product-specific work. Evolve Invoice includes the licensed DigiTax connector source; provider access, credentials, current authority requirements and live certification are separate. No compliance certification or live payment connection is claimed.

**Production readiness:** Deployment, authentication/permission acceptance, backup/restore, customer data migration, hardware testing and operational support must be completed per application. The finished scope here is source import, Evolve identity, provenance and the documented checks.

Prepared with ChatGPT assistance for source selection, import, branding and verification.
