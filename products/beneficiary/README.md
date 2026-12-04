# Evolve Beneficiary

Category **174**. Product ID: **evolvebeneficiary**.

Evolve Beneficiary imports the complete OpenG2P Registry and Program source trees, pinned to the exact commits in their `UPSTREAM.json` files. They provide registrants, households/groups, enrollment, eligibility, program cycles, entitlements and payment-manager foundations.

## Evolve identity

The installed `g2p_theme` is branded with **Evolve Beneficiary** in the actual Odoo backend title, login/reset logos, favicon, navigation and primary buttons. [branding-patches.json](branding-patches.json) records the exact changed upstream files. Original copyrights, module names and LGPL licences remain intact. The upstream OpenG2P image files are retained even where the Evolve theme selects new artwork.

## Runtime and setup

These are **Odoo 17 addons**, and require an Odoo 17 installation, PostgreSQL and the dependency addons requested by their manifests. They cannot be attached to this repository’s Odoo 20 Restaurant installation. This import does not provide a preconfigured, running OpenG2P distribution.

1. Provision a separate Odoo 17 environment using the [OpenG2P deployment documentation](https://docs.openg2p.org).
2. Add the absolute paths of this directory’s `registry/` and `program/` directories to the Odoo addons path, along with the distribution’s dependency addons.
3. Follow the OpenG2P distribution instructions for external Python packages, `queue_job`, Form.io addons, registry services and the selected payment/identity adapters. Selecting optional addons may introduce further dependencies.
4. Create a new database with demonstration data disabled and install `g2p_registry`, `g2p_programs` and `g2p_theme` with the matching dependencies. The imported theme contains the Evolve identity; restart Odoo and regenerate its assets after installation.
5. Configure the operating organization, country, timezone, roles, enrollment fields, eligibility rules and approved data-retention policies before importing real beneficiaries.

Use [Registry README](registry/README.md) and [Program README](program/README.md) for the included addon inventories. No payment credentials, recipient identities or production services are supplied.

## Nigeria adaptation and acceptance

Configure local geography and identifiers, informed consent, duplicate detection, entitlement currency (NGN), approval segregation and auditable payment reconciliation. Nigeria-specific bank/identity APIs, offline enrollment and local reporting are integration work. Upstream M-Pesa or other country-specific payment modules are examples, not Nigerian payment integrations.

Source completeness, licence hashes, changed template XML and JavaScript syntax are checked. Database installation, external addon resolution, enrollment permissions, disbursements and end-to-end acceptance have not been run.
