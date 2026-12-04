# Evolve

Twenty business software offerings with Evolve identities and pinned open-source foundations. Full imported source lives in this repository; each application retains its upstream licence and notices.

## Product catalogue

The product IDs use names such as `evolvehotel` and `evolveschool`. Display names use **Evolve Hotel** and **Evolve School**. Twelve offerings share the Frappe/ERPNext source family and an Evolve branding extension; the remaining offerings have separate application stacks. Each customer deployment must have its own configured site/tenant and access controls.

| # | Product ID | Application and setup | Foundation |
| ---: | --- | --- | --- |
| 1 | `evolveretail` | [Evolve Retail](products/retail/README.md) | ERPNext |
| 2 | `evolvehotel` | [Evolve Hotel](products/hotel/README.md) | QloApps |
| 3 | `evolveschool` | [Evolve School](products/school/README.md) | Frappe Education + ERPNext |
| 4 | `evolvepharmacy` | [Evolve Pharmacy](products/pharmacy/README.md) | ERPNext + Marley |
| 5 | `evolvehospital` | [Evolve Hospital](products/hospital/README.md) | Marley + ERPNext |
| 6 | `evolverestaurant` | [Evolve Restaurant](products/restaurant/README.md) | Odoo Community |
| 7 | `evolveaccounting` | [Evolve Accounting](products/accounting/README.md) | ERPNext |
| 8 | `evolveerp` | [Evolve ERP](products/erp/README.md) | ERPNext |
| 9 | `evolvehr` | [Evolve HR](products/hr/README.md) | Frappe HRMS + ERPNext |
| 10 | `evolvewarehouse` | [Evolve Warehouse](products/warehouse/README.md) | ERPNext Stock |
| 11 | `evolvedelivery` | [Evolve Delivery](products/delivery/README.md) | Fleetbase + Fleet-Ops + Navigator |
| 12 | `evolvecrm` | [Evolve CRM](products/crm/README.md) | Frappe CRM |
| 13 | `evolveprocurement` | [Evolve Procurement](products/procurement/README.md) | ERPNext Buying |
| 14 | `evolveproperty` | [Evolve Property](products/property/README.md) | ERPNext + original Evolve extension |
| 15 | `evolvemanufacturing` | [Evolve Manufacturing](products/manufacturing/README.md) | ERPNext Manufacturing |
| 16 | `evolvefleet` | [Evolve Fleet](products/fleet/README.md) | Traccar server + web |
| 17 | `evolvefacilities` | [Evolve Facilities](products/facilities/README.md) | openMAINT + CMDBuild |
| 18 | `evolveassets` | [Evolve Assets](products/assets/README.md) | Snipe-IT |
| 19 | `evolvebooking` | [Evolve Booking](products/booking/README.md) | Easy!Appointments |
| 20 | `evolvecooperative` | [Evolve Cooperative](products/cooperative/README.md) | Fineract + Mifos Web App |

Evolve Property includes an original property model scaffold over ERPNext; complete lease/billing workflows remain development work. Evolve Facilities is co-branded with openMAINT/CMDBuild because their published terms require retained logos/notices. These are source foundations with branding, not a claim that all twenty systems have passed production acceptance.

## Existing companion applications

| Application | Setup and source licences |
| --- | --- |
| Evolve Inventory | [Barcode scanning, stock counts and transfers](products/inventory/README.md) |
| Evolve Marketplace | [Buyer storefront, seller workspace and marketplace administration](products/marketplace/EVOLVELABX.md) |

The existing Inventory, Marketplace, Booking and Delivery integrations were retained.

## Start here

- [Machine-readable catalogue](catalog/products.json) maps every product ID to its source and setup guide.
- [Pinned source register](catalog/sources.lock.json) records upstream releases, commits and licence paths.
- [Shared Frappe setup](products/_frappe/README.md) covers the ERP-family profiles.
- [Brand assets and conventions](branding/README.md) documents names, colours and retained attribution.
- [Import and update policy](docs/FOUNDATION_IMPORTS.md) explains how to maintain the imported sources.
- [Executed verification and remaining runtime checks](docs/IMPORT_VALIDATION.md) separates checked changes from untested integrations.

```sh
python3 scripts/evolve.py list
python3 scripts/evolve.py show evolvehotel
python3 scripts/check_catalog.py
```

Run each product using its own setup guide. This monorepo has no universal start command: PHP, Python, Java, Node and mobile applications require their respective runtimes. Credentials, payment providers, domains, customer data and production deployment are configured separately.
