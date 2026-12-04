# Imported foundations and updates

## Layout

- `foundations/frappe/`: complete, pinned Frappe, ERPNext, HRMS, CRM, Education, Marley and Lending source trees.
- `products/_frappe/`: the original Evolve branding app and common installation instructions.
- `products/<name>/`: each product's setup guide, product profile or independent source tree, branding and deployment configuration.
- `branding/`: shared Evolve identity and palette.
- `catalog/products.json`: fifty requested product identities plus the existing Inventory and Marketplace companions.
- `catalog/sources.lock.json`: exact upstream repositories, refs, commits, licence paths/hashes and source-file lists.

Imports contain tracked source files, not nested Git repositories. Compressed file lists under `catalog/upstream-files/` record the original tracked paths. This matters because some upstream `.gitignore` patterns also match files intentionally committed upstream. The catalogue check with `--require-git-index` detects accidental omissions when staging this monorepo.

The Traccar server's web submodule is supplied by the separately pinned `products/fleet/web` checkout. openMAINT application data/workflows are supplied alongside CMDBuild source; the compiled WAR is fetched by its documented deployment helper rather than committed as a large binary.

## Product identity and shared code

Names such as Evolve Retail, Evolve Accounting, Evolve ERP, Evolve Procurement and Evolve Manufacturing select different product profiles over one ERPNext source tree. School, Hospital, Pharmacy, HR and CRM add their appropriate upstream apps. They do not need duplicate copies of the same ERPNext source.

Use the Evolve branding extension for each Frappe site, and the product-specific module/settings for independent apps. Preserve customer configuration when upgrading. Product names do not change original Python/Java/PHP namespaces, database tables, Angular selectors or API endpoints.

The property offering has an original Evolve model scaffold. No ambiguously licensed PropMS code was imported. Full lease invoicing, deposits, tenant portal and other domain workflows still require implementation and acceptance.

## Repeatable update procedure

1. Read the product guide and upstream compatibility requirements. Choose an exact released ref/commit, including matching extensions or frontend/backend versions.
2. Import the new tracked source into an isolated branch. Retain copyright statements, all licence files, notices, module terms and any required UI attribution.
3. Reapply the small documented Evolve branding changes or update the branding extension. Do not globally replace upstream package names.
4. Update the component `UPSTREAM.json`, source register, licence hashes and compressed tracked-path list. A licence change requires deliberate review; do not automatically accept a new hash.
5. Run `python3 scripts/check_catalog.py --require-git-index` after staging. Run the affected application's build and the workflows covered by its branding or integration changes.
6. Test database migrations and customer configuration separately before updating a running customer deployment.

## Licence scope

This is a mixed-licence repository. A product name or top-level directory does not replace an upstream licence. Refer to the exact files linked in the source register. Frappe's MIT framework does not change ERPNext's GPL licence; Apache Fineract's Apache licence does not change Mifos Web App's MPL licence. QloApps modules have their own terms. Evolve Facilities retains the upstream marks required by openMAINT/CMDBuild.

No paid Odoo Enterprise modules, proprietary add-ons, commercial OEM keys or unlicensed third-party assets were imported. Source availability and attribution obligations continue to apply to modified covered applications when distributed or offered over a network, as their licences specify.

## Products 151–180

Thirty additional Evolve product identities are mapped into the same catalogue. They add 23 pinned source component records, including three licensed OpenELIS helper submodules; shared Frappe, farmOS and Hypha sources are reused through separate product profiles rather than duplicated. The new tracked-file inventories contain 70,231 imported upstream file paths.

Unexpanded Condo extension gitlinks and OpenELIS helpers without verified licence grants are listed in their `UPSTREAM.json` records with exact URLs and commits. They are not included in the imported-file totals and must not be described as delivered functionality. The root repository contains real application source files for the included components, rather than unresolved source submodules.

Review each product README before deployment. ERP profiles, OpenG2P addons, OpenMRS queue modules and the Lulan API have different runtime/dependency requirements. A branded vertical profile is not a completed custom domain implementation. In particular, Funeral, Mortuary, Waste, Aquaculture, Guard and several administrative workflows still need the work described in their guides.

For a sparse checkout that contains only this new batch, run `python3 scripts/check_catalog.py --new-import --require-git-index`. A complete checkout must pass the default full catalogue check. The publication process reconstructs pinned sources, applies only the reviewed Evolve file overlay, and requires the resulting entire Git tree to match the locally verified tree before publishing a branch.
