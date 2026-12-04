# Import and branding verification — 4 December 2026

## Delivered source and identity

The catalogue contains **20 requested Evolve offerings** and the two existing Inventory/Marketplace companion applications. Twelve offerings use the shared Frappe source family and an original Evolve branding extension. Independent applications have their own source trees and product branding.

The source register covers **25 pinned component records**: 14 new top-level source imports, two expanded frontend submodules, and nine component records already present in EVOLVE. The new import inventories account for **107,345 upstream paths**, including explicitly resolved submodule entries. Source files are present in the repository; this is not a collection of clone links or empty submodules.

The existing Delivery, Booking, Inventory and Marketplace implementation files were retained. Their previous verification results are described in their existing READMEs and were not re-executed as part of this import.

## Checks executed

| Area | Result | Practical limit |
| --- | --- | --- |
| Catalogue and source register | All 20 names, IDs, directories, setup guides, source pins, profile names and licence hashes verified. Original tracked-path inventory checked. | Does not prove runtime or business correctness. |
| Shared Frappe layer | Seven offline contract checks passed, including site separation, preserved internal IDs, supported setting fields and website identity through serialized boot. Python/JS syntax and declared dependency ranges checked. | No live Frappe Bench, database migrations or full SPA builds. Pinned ERPNext requires Python 3.14; the execution runtime has Python 3.12. |
| Hotel | All 8,460 original QloApps files present and byte-identical before Git import. DOM branding checks passed for login, storefront, administration, subdirectory assets, repeat execution and retained attribution. New PHP parsed with php-parser 3.7.0. | PHP runtime/Composer/Docker unavailable; booking, payments and database startup not executed. |
| Restaurant | All 51,609 original Odoo files present and byte-identical before Git import. Addon dependencies, asset paths and inherited XML targets checked against the pinned Community source. Python, JS, shell, SVG and Compose checks passed. | No running PostgreSQL/Odoo instance or live POS/hardware workflow. |
| Fleet | Branded icons generated; Vite production build and focused ESLint passed. Runtime XML and Compose parsed. Server web gitlink resolves to its exact pinned web source. | Java dependency download failed with network-unreachable error; backend/container/device ingestion not run. |
| Assets | Complete Snipe-IT source and original licence retained. Evolve setup/site-name/logo/theme changes connected to the source views and configuration. Compose parsed. | PHP, Composer, Blade execution, migrations and native test suite not run. |
| Facilities | Official openMAINT resource and WAR hashes verified. Both exact database model/workflow dumps decompressed and hash-checked. Branded WAR preserved all 4,311 original archive entries; only UI entry HTML changed and two co-brand assets were added. JS syntax passed. | Java 25, Tomcat and PostgreSQL runtime not provisioned; database restore, login and maintenance workflows not run. |
| Cooperative | Frozen npm installation, Angular type/template compilation and optimized production build passed. Actual Angular proxy loader, fixed/selectable backend behavior and branding asset paths checked. | Backend/database/financial transactions not run. Browser rendering could not be checked because Chromium download returned HTTP 403. |

Cooperative's first two-worker build was killed with exit 137. A serialized build succeeded with `NODE_OPTIONS=--max-old-space-size=3072 NG_BUILD_MAX_WORKERS=1 NG_BUILD_PARALLEL_TS=0 GOMAXPROCS=2`. The build reported Browserslist/CommonJS optimization warnings and eight skipped CSS selector rules. Those warnings are not represented as a clean warning-free build.

Product-specific evidence is retained in the Hotel/Restaurant/Cooperative `VALIDATION.json` files, `products/_frappe/verification.json`, and the Fleet/Assets/Facilities upstream records and READMEs. The root GitHub Actions workflow repeats catalogue checks, branding contracts and the Fleet/Cooperative web builds; configured CI is distinct from an observed completed remote run.

## Integration review fixes

- Education's asset symlink now resolves relatively to its application-root `node_modules` directory, replacing an upstream absolute developer-machine path. The original and replacement link targets are recorded by hash. All tracked symlinks are relative and resolve inside the repository.

- Standard Frappe website pages now receive the selected product identity in the actual serialized `boot` object. Existing boot fields are preserved. Wrapped `apps_data` values are handled without changing internal application identifiers.
- The Cooperative development proxy uses the installed Angular loader's supported object format.
- Fixed-backend Cooperative deployments ignore an older server cached in browser storage. Explicit server-selection deployments retain their configured choice.
- Cooperative's web-only Compose example requires an explicit backend origin and does not inject upstream public demonstration URLs.

## Scope that remains separate from this import

**Evolve Property** contains ERPNext plus original Property and Lease DocType scaffolding. Complete lease invoicing, deposits, tenant portal and collection workflows remain development work.

**Evolve Facilities** is co-branded. Required openMAINT/CMDBuild logos, links and legal notices remain in place. The exact openMAINT database resources are present; its large compiled WAR is downloaded and verified by the documented preparation helper.

**Evolve Cooperative** deliberately uses Fineract 1.14.0 with the published Mifos frontend release that explicitly supports it. The newer Fineract 1.16.1 from the research has not been qualified with that frontend. Upgrade/security qualification and financial workflow acceptance are required before using live financial data.

No customer services, payment gateways, domains, live credentials or production deployments were provisioned by this change. Source import, application branding and successful builds are the completed scope; production acceptance requires each product's documented runtime and business checks.
