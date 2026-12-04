# Evolve: open-source foundations for 30 Nigerian business products

**Research snapshot: 4 December 2026 · Categories 151–180**

## Recommended direction

Several strong open-source foundations exist, but there are not 30 equally mature, complete Nigerian products ready to clone and sell. Reuse a small portfolio of maintained platforms, localize their workflows, and develop the missing vertical modules. Newer specialist repositories should enter a limited pilot before commercial commitments.

The existing [Evolve repository](https://github.com/paullight1/EVOLVE) contains `products/delivery` based on Fleetbase (AGPL), `products/inventory` based on InvenTree (MIT), plus booking and marketplace products. Reuse these where their actual capabilities fit.

### How to read the decisions

- **Clone/localize:** substantial existing match; implementation and acceptance testing remain necessary.
- **Customize:** important industry or Nigerian workflows require development.
- **Pilot:** promising but insufficiently proven for commercial commitments.
- **Gap:** no credible maintained, complete dedicated product verified; not proof that none exists anywhere.

### Evidence and limits

Research checked current GitHub metadata, actual licence files, READMEs, releases and official product/regulator documentation. No application was installed, deployed, load-tested or independently security-audited. Upstream activity does not guarantee support. Nigerian adaptations are proposed work unless identified as documented native functionality.

## Recommended repository groups

This is a productization sequence based on reuse, workflow fit and implementation risk, not a Nigerian market-size ranking. Suggested destinations below are a future directory plan; they have not been created.

| Evolve group | Upstream foundation | Categories | Adoption decision |
|---|---|---|---|
| `products/business` | [ERPNext](https://github.com/frappe/erpnext), compatible [Frappe](https://github.com/frappe/frappe) | 151, 158, 163, 177, 178 | One shared upstream, separate vertical apps/configuration and client deployments. |
| `products/attendance` | [Frappe HR](https://github.com/frappe/hrms) | 169, workforce portion of 170 | Compatible extension of the business stack. |
| `products/estate` | [Condo](https://github.com/open-condo-software/condo) | 153, 154 | Estate platform; rent/payment extension still required. |
| `products/membership` | [CiviCRM](https://github.com/civicrm/civicrm-core) | 175; smaller 174 deployments | Prioritize for association/nonprofit customers. |
| `products/grants` | [Hypha](https://github.com/HyphaApp/hypha) | 173, 176 | Shared source for grants and scholarship configurations. |
| `products/farm` | [farmOS](https://github.com/farmOS/farmOS) | 160, 161; general agricultural records for 159 | Livestock first; develop aquaculture screens and metrics. |
| `products/construction` | [OpenProject](https://github.com/opf/openproject) | 162 | Established planning; BuildSuite remains a specialist pilot. |
| `products/laboratory` | [OpenELIS Global](https://github.com/DIGI-UW/OpenELIS-Global-2) | 164 | Start with a clinical laboratory implementation partner. |
| `products/delivery` — already present | Fleetbase components already imported | 155; dispatch portion of 166 | Extend existing source; terminal seats/ticketing are separate work. |
| `products/inventory` — already present | InvenTree components already imported | Parts/stock support where appropriate | Define the system of record before integrating overlapping ERP inventory. |

Add Lending, OpenG2P, OpenMRS, Xibo and specialist pilots when their customer requirements justify another application. The Nigeria invoicing connector and EXIM are ERP extensions rather than standalone services. BuildSuite targets ERPNext v16 while the reviewed EXIM repository targets version 15; do not assume that every add-on can share one deployment without a compatibility check.

## Product-by-product findings

### Facilities, property and personal services

#### 151. Computerized maintenance management (CMMS)

**Choice:** [ERPNext asset maintenance extended into CMMS](https://github.com/frappe/erpnext) · **Licence:** GPL-3.0.

**Decision:** Customize established platform. **Stack:** Python/Frappe, JavaScript, MariaDB, Redis; Bench or Docker deployment.

**Documented foundation:** Asset register, maintenance tasks, periodicity, responsible staff, calibration flags, maintenance logs; accounting/inventory available in same ERP.

**Nigerian product work:** Generator running-hour/service schedules, water pumps, power/telecom facilities, technician mobile screens, fault tickets, spare parts, diesel and downtime costs; confirm which advanced CMMS workflows need custom code.

**Alternative / limitation:** Grashjs/cmms (Atlas CMMS), AGPL-3.0 core; more direct dedicated work-order/preventive-maintenance option but README requires commercial licence for white labelling/custom branding/advanced features. openMAINT AGPL with mandatory clickable logo and subscriber mobile/portal; not a cleaner full white-label alternative.

**Maturity:** Established ERP; choose a compatible stable release.

**Evidence:** [docs.frappe.io: asset maintenance](https://docs.frappe.io/erpnext/asset-maintenance); [erpnext licence](https://github.com/frappe/erpnext/blob/develop/license.txt); [Grashjs/cmms](https://github.com/Grashjs/cmms); [www.openmaint.org: license](https://www.openmaint.org/en/download/license); [www.openmaint.org: home](https://www.openmaint.org/en/home).

#### 152. Visitor management

**Choice:** [VisitorPortal](https://github.com/P0etInc0de/VisitorPortal) · **Licence:** GPL-3.0-or-later.

**Decision:** Pilot and harden; production readiness has not been verified. **Stack:** PHP 8.4, Laravel 12, Livewire, Filament 5, MariaDB 11.4, Docker Compose; Gotenberg PDF service.

**Documented foundation:** Pre-registration, receptionist check-in/out, PDF badges, email notifications, welcome displays, roles, MFA/OIDC, environment-driven white-label branding, multiple locations within one organisation.

**Nigerian product work:** Gate officer view, resident/host approvals, QR/one-time pass expiry, Nigerian phones, WhatsApp/SMS connector, outage recovery, visitor data retention. No self-check-in yet. Separate legal organisations need separate instances or new multi-organisation tenant isolation.

**Alternative / limitation:** neozhu/visitormanagement Apache-2.0: richer photo/e-signature/booking/SMS template feature list, established 2022 origin, but source still targets .NET7 and SQL Server; runtime modernization before pilot. VisitorPortal chosen for current PHP stack and documented limitations, not greater maturity.

**Maturity:** Created February 2026; last push October 2026; student-origin pilot.

**Evidence:** [VisitorPortal: known-limitations.md](https://github.com/P0etInc0de/VisitorPortal/blob/develop/docs/known-limitations.md); [neozhu/visitormanagement](https://github.com/neozhu/visitormanagement); [visitormanagement: Blazor.Server.UI.csproj](https://github.com/neozhu/visitormanagement/blob/main/src/Blazor.Server.UI/Blazor.Server.UI.csproj).

#### 153. Estate management

**Choice:** [Condo](https://github.com/open-condo-software/condo) · **Licence:** MIT.

**Decision:** Clone and localize. **Stack:** Node 24, JavaScript, PostgreSQL 16.4, Redis 6.2, optional S3, Docker; monorepo plus background worker.

**Documented foundation:** Properties, residents/contacts, maintenance/support tickets, payment tracking, invoices, service marketplace, extension mini-apps.

**Nigerian product work:** Estate levies/service-charge schedules, house/plot/unit numbering, NGN and local payment reconciliation, visitor/security integration, utilities/generator service charges, residents portal workflows.

**Alternative / limitation:** ORPM for simpler landlord records, but less direct estate-service coverage. Avoid treating Condo payment tracking as Paystack/Monnify integration.

**Maturity:** Established since 2021; active 4 December 2026.

**Evidence:** [condo licence](https://github.com/open-condo-software/condo/blob/main/LICENSE).

#### 154. Rent collection management

**Choice:** [Condo rental extension for unified estate/rent offering; ORPM for standalone landlord records](https://github.com/open-condo-software/condo) · **Licence:** MIT.

**Decision:** Customize; local collections are not ready-made. **Stack:** Condo Node/PostgreSQL; ORPM PHP/MySQL; OpenProperty React/Hono/SQLite.

**Documented foundation:** Condo properties/invoices/payment tracking. ORPM: landlords, properties, units, applications, leases, tenants, histories, per-table permissions, reports. OpenProperty: monthly rent ledger, CSV bank matching, partial payment status, draft late-reminder text, maintenance.

**Nigerian product work:** Annual/quarterly/flexible rent terms, deposits/service charges separate from rent, payer allocation, automated receipts and reminder delivery, bank-transfer/Paystack/Monnify reconciliation; none verified as turnkey Nigerian collection connector.

**Alternative / limitation:** bigprof-software/online-rental-property-manager MIT is established and maintained (release 26.14 July 2026) but not payment processing. clawnify/OpenProperty MIT is a modern starter (April 2026 onward), monthly model, no payment processing, no automated sending, no public tenant/owner portal. Latest MicroRealEstate is SUL 2.0 source-available, commercially restricted; exclude from free commercial shortlist.

**Maturity:** Condo active December 2026; ORPM release 26.14 July 2026; OpenProperty is a young 2026 starter.

**Evidence:** [bigprof-software/online-rental-property-manager](https://github.com/bigprof-software/online-rental-property-manager); [clawnify/OpenProperty](https://github.com/clawnify/OpenProperty); [microrealestate licence](https://github.com/microrealestate/microrealestate/blob/main/LICENSE.md).

#### 155. Waste collection management

**Choice:** [Reuse existing Fleetbase delivery foundation, add waste workflows](https://github.com/fleetbase/fleetbase) · **Licence:** AGPL for the existing Evolve Fleetbase foundation; preserve component-specific notices.

**Decision:** No mature turnkey Nigeria waste operator system verified; customize logistics platform. **Stack:** Existing Evolve Fleetbase stack; no second copy needed.

**Documented foundation:** Existing delivery/fleet foundation as recorded in the [Evolve delivery README](https://github.com/paullight1/EVOLVE/tree/main/products/delivery); waste-specific subscriptions and weighbridge billing require new work. The existing delivery integration has not yet passed a complete end-to-end deployment check.

**Nigerian product work:** Household subscriptions, recurring routes, collector allocation, proof of pickup, missed pickup/retries, weight/volume loads, disposal destination, invoices, local transfer reconciliation and weak-network operation.

**Alternative / limitation:** Ayokanmi-Adejola/Waste-Management is a Nigerian pickup UI prototype, React/TS/Leaflet/Supabase files; last push 6 May 2025; payment and real-time status explicitly future enhancements. README says MIT but actual LICENSE is GPL-3.0: treat as licensing discrepancy and don't ingest blindly. USEPA/haztrak MIT is US hazardous-waste e-Manifest example, not municipal pickup operations.

**Maturity:** Waste-specific operation remains new development on the existing logistics base.

**Evidence:** [Ayokanmi-Adejola/Waste-Management](https://github.com/Ayokanmi-Adejola/Waste-Management); [Waste-Management licence](https://github.com/Ayokanmi-Adejola/Waste-Management/blob/main/LICENSE); [USEPA/haztrak](https://github.com/USEPA/haztrak).

#### 156. Funeral service management

**Choice:** [Custom Frappe application; no credible maintained dedicated ready-to-sell package verified](https://github.com/frappe/frappe) · **Licence:** MIT framework; ERPNext GPL-3.0 if reused.

**Decision:** Build vertical; no mature dedicated candidate verified in this review. **Stack:** Frappe Python/JS/MariaDB, optional ERPNext billing/inventory.

**Documented foundation:** Framework supplies forms, roles, record permissions, attachments, APIs/reports; funeral case workflow must be built.

**Nigerian product work:** Deceased/family contacts, identity records, service packages and instalments, caskets, transport/hearse calendar, burial/ceremony scheduling, documents, family-authorized release handover.

**Alternative / limitation:** 508-dev/librefuneralhome AGPL-3.0-or-later is research-stage with no implementation/release promised. Petramuthoni/MorgueManagementSystem PHP no detected project licence, last push 25 August 2021. These are not commercial-ready clones.

**Maturity:** Dedicated candidates were research-only, old or inadequately licensed.

**Evidence:** [508-dev/librefuneralhome](https://github.com/508-dev/librefuneralhome); [Petramuthoni/MorgueManagementSystem](https://github.com/Petramuthoni/MorgueManagementSystem); [frappe licence](https://github.com/frappe/frappe/blob/develop/LICENSE); [docs.frappe.io: introduction](https://docs.frappe.io/framework/user/en/introduction).

#### 157. Mortuary management

**Choice:** [Custom Frappe app with hospital integration; no credible production-grade dedicated clone verified](https://github.com/frappe/frappe) · **Licence:** MIT framework.

**Decision:** Build vertical; existing samples unsuitable. **Stack:** Frappe Python/JS/MariaDB; integrate hospital EMR by API.

**Documented foundation:** Framework records/permissions/attachments; admission/storage/discharge chain must be custom.

**Nigerian product work:** Unique body identifiers, deceased/next-of-kin documents, rack/fridge locations, body movements with audit history, storage charges, authorized release verification, temperature/equipment alerts, hospital/police/coroner document workflow where applicable.

**Alternative / limitation:** AY1920S1-CS2103T-T13-2/main (Mortago) MIT JavaFX desktop/CLI tracks bodies/fridges/workers; explicitly derived from student AddressBook project, last push July 2023. paulkumz/mortuary-management README merely Laravel template and framework licence, not verified application licence.

**Maturity:** Mortago is a student sample; last push July 2023.

**Evidence:** [AY1920S1-CS2103T-T13-2/main](https://github.com/AY1920S1-CS2103T-T13-2/main); [paulkumz/mortuary-management](https://github.com/paulkumz/mortuary-management); [frappe licence](https://github.com/frappe/frappe/blob/develop/LICENSE).

### Production and agriculture

#### 158. Water production management

**Choice:** [ERPNext Manufacturing + Quality + Stock](https://github.com/frappe/erpnext) · **Licence:** GPL-3.0.

**Decision:** Customize established manufacturing ERP; no mature dedicated sachet-water OSS verified. **Stack:** Python/Frappe, MariaDB, Redis, Docker.

**Documented foundation:** BOMs/work orders, incoming/in-process/outgoing quality inspections, stock, batches, production costing, delivery and invoicing.

**Nigerian product work:** Sachet/bag/carton/bottle unit conversions, rolls/preforms/caps/labels consumption, batch yield/waste, water-test and cleaning records, shelf life/recall traceability, generator energy/diesel costs, distributor credit and dispatch; align local SOP records with NAFDAC requirements without claiming software certification.

**Alternative / limitation:** Kaslir/Water-Production-and-Sales-Management-System AquaTrack: Laravel 13/PHP 8.4/MySQL plus Python forecasts; university capstone, synthetic records, single-truck Nairobi workflow, no project licence detected, hosted production deployment not complete. Not eligible as freely commercializable turnkey clone.

**Maturity:** Established manufacturing base; water-specific local product remains configuration and development.

**Evidence:** [docs.frappe.io: quality inspection](https://docs.frappe.io/erpnext/quality-inspection); [docs.frappe.io: process manufacturing](https://docs.frappe.io/erpnext/process-manufacturing); [Kaslir/Water-Production-and-Sales-Management-System](https://github.com/Kaslir/Water-Production-and-Sales-Management-System); [nafdac.gov.ng: Guidelines for Inspection and Requirements for Packaged Water Facility in Nigeria.pdf](https://nafdac.gov.ng/wp-content/uploads/Files/Resources/Guidelines/FSAN_2023_To_2028/Guidelines-for-Inspection-and-Requirements-for-Packaged-Water-Facility-in-Nigeria.pdf).

#### 159. Poultry management

**Choice:** [Cluckwork for layer/egg farms; farmOS for broad livestock record foundation](https://github.com/mforce/cluckwork) · **Licence:** MIT.

**Decision:** Promising dedicated clone for pilot; not complete poultry ERP. **Stack:** .NET10 ASP.NET Core, React 19/Vite/TS, PostgreSQL; single API+SPA Docker container; local Aspire stack includes Redis.

**Documented foundation:** Farms/houses/flocks, daily eggs by grade, lot traceability/FIFO allocation, medication-restricted lots, sales/customer orders, stock, operational KPIs, revenue/expense summaries, tenant structure.

**Nigerian product work:** 30-egg crate/size grades and broken-egg conventions, feed bag/kg costs, mortality/culls/medication policy validation, NGN distributor balances, staff-friendly low-bandwidth entry. Broiler, hatchery, breeder full operations not shipped just because data-model classifications exist.

**Alternative / limitation:** farmOS GPL-2.0 established general farm records for broad/broiler operations but poultry dashboards, feed-conversion metrics and accounting need development. Small school repos often lack credible maintenance and licensing.

**Maturity:** Created July 2026; v1.2.1 released November 2026; layer/egg focus.

**Evidence:** [cluckwork licence](https://github.com/mforce/cluckwork/blob/main/LICENSE); [cluckwork: v1.2.1](https://github.com/mforce/cluckwork/releases/tag/v1.2.1); [farmos.org: assets](https://farmos.org/guide/assets/); [farmOS/farmOS](https://github.com/farmOS/farmOS).

#### 160. Livestock management

**Choice:** [farmOS](https://github.com/farmOS/farmOS) · **Licence:** GPL-2.0 (repository designation).

**Decision:** Clone stable release and customize livestock UX. **Stack:** PHP/Drupal; Docker recommended; SQL database; API OAuth2.

**Documented foundation:** Individual animals and head-count assets, species/breed hierarchy, herd/group membership history, movement/grazing logs, medical and birth logs, quantities such as weight/count/temperature, mapping.

**Nigerian product work:** Local species/breed catalogues, simple farmer mobile entry, feed/vet costs, mortality/weight/growth summaries, cattle/goat/sheep/pig sales and slaughter traceability as appropriate; dedicated accounting/payment integration; offline capture must be separately validated.

**Alternative / limitation:** ekylibre/ekylibre AGPL-3.0 Rails/PostgreSQL/PostGIS broad FMIS, older established project but larger agricultural ERP/localization burden; TPT agriculture Apache2 offline desktop is new May 2026, 1 star and no mature evidence, secondary exploratory only.

**Maturity:** Established since 2014; stable 3.5.12 released 27 November 2026; default 4.x is development.

**Evidence:** [farmOS licence](https://github.com/farmOS/farmOS/blob/4.x/LICENSE.txt); [farmos.org: assets](https://farmos.org/guide/assets/); [farmos.org: quantities](https://farmos.org/guide/quantities/); [farmos.org: install](https://farmos.org/hosting/install/); [ekylibre/ekylibre](https://github.com/ekylibre/ekylibre); [tpt-solutions/tpt-agriculture](https://github.com/tpt-solutions/tpt-agriculture).

#### 161. Fish farm / aquaculture management

**Choice:** [farmOS](https://github.com/farmOS/farmOS) · **Licence:** GPL-2.0.

**Decision:** CUSTOMIZE; no mature dedicated turnkey system verified. **Stack:** PHP / Drupal; Docker; SQL database.

**Documented foundation:** Water assets for ponds; animal assets with head-count inventory; groups, movements, input/harvest/medical/lab-test logs and quantitative measurements.

**Nigerian product work:** Create catfish/tilapia batch screens, stocking/grading, feed-conversion calculations, mortality/biomass, dissolved oxygen/pH/ammonia alerts, harvest sales, feed costs in NGN and offline data-entry queue. These are proposed additions, not claimed native fish workflows.

**Alternative / limitation:** AquaPulse is a domain-specific reference but not an approved clone: pragalbhdwivedi/aquapulse README calls it active prototype/internal beta, default mock/in-memory; API has no detected license, production hardening and Postgres cutover incomplete. AquaFarm-Management also no detected license.

**Maturity:** Established base, created 2014; stable 3.5.12 released 2026-11-27; default 4.x is development.

**Evidence:** [farmos.org: assets](https://farmos.org/guide/assets/); [farmos.org: logs](https://farmos.org/guide/logs/); [farmos.org: quantities](https://farmos.org/guide/quantities/); [pragalbhdwivedi/aquapulse](https://github.com/pragalbhdwivedi/aquapulse).

### Operational, healthcare and workforce products

#### 162. Construction site management

**Choice:** [OpenProject Community](https://github.com/opf/openproject) · **Licence:** GPL-3.0.

**Decision:** CUSTOMIZE established project core; PILOT specialist ERP add-on. **Stack:** Ruby on Rails / TypeScript; PostgreSQL; Docker.

**Documented foundation:** Work packages, Gantt planning, dependencies, tasks/issues, time and cost tracking, project collaboration. Edition-dependent advanced features must be checked; not an off-the-shelf Nigerian contractor ERP.

**Nigerian product work:** Site diaries, photo evidence, BOQ variations, subcontractor certificates/retention, local materials and labour rates, petty cash, NGN estimates and document approval flows.

**Alternative / limitation:** https://github.com/BuildSuite-io/buildsuite_core — MIT, Python/Vue Frappe + ERPNext v16; BOQ revisions, rate library, work packages, scope changes, material procurement/consumption, measurement books, subcontract bills, daily muster, plant usage and project P&L. Explicitly beta; created May 2026; active 4 December 2026; no stable GitHub release. Client progress billing/client retention missing; timesheet is a private app. Setup seeds Indian GST and accounts—must replace for Nigeria. ERPNext dependency retains GPL obligations.

**Maturity:** Established since 2012; active 2026-12-04; v18.0.1 released 2026-12-03.

**Evidence:** [www.openproject.org: www.openproject.org](https://www.openproject.org/); [BuildSuite-io/buildsuite_core](https://github.com/BuildSuite-io/buildsuite_core); [buildsuite_core licence](https://github.com/BuildSuite-io/buildsuite_core/blob/version-16/license.txt); [www.buildsuite.io: open source.html](https://www.buildsuite.io/open-source.html).

#### 163. Equipment maintenance scheduling

**Choice:** [ERPNext Asset Maintenance](https://github.com/frappe/erpnext) · **Licence:** GPL-3.0.

**Decision:** NATIVE module + localized configuration. **Stack:** Python / JavaScript Frappe; MariaDB; Redis; Bench / Docker.

**Documented foundation:** Periodic maintenance tasks, maintenance teams and assignees, certificate requirements, generated maintenance logs, calibration/cleaning/certification tasks; separate repair workflow for failure, downtime and repair costs.

**Nigerian product work:** Generator run-hours and service triggers, diesel-linked records, borehole/pump schedules, meter readings, technician WhatsApp/SMS, spare parts and job-cost reporting. Runtime-based triggers require validation/custom work, not a native claim here.

**Alternative / limitation:** Atlas CMMS https://github.com/Grashjs/cmms — AGPLv3 core, Spring Boot/React/React Native; stronger dedicated CMMS. Current README says commercial license required for white-label/custom branding and advanced features. Conditional evaluation only.

**Maturity:** Established maintained ERP; pin a supported stable branch/tag compatible with other Frappe apps.

**Evidence:** [docs.frappe.io: asset maintenance](https://docs.frappe.io/erpnext/asset-maintenance); [Grashjs/cmms](https://github.com/Grashjs/cmms).

#### 164. Laboratory information management

**Choice:** [OpenELIS Global](https://github.com/DIGI-UW/OpenELIS-Global-2) · **Licence:** MPL-2.0.

**Decision:** STRONG dedicated clinical base; choose lab type. **Stack:** Java/Spring + React; PostgreSQL; Docker.

**Documented foundation:** Clinical/public-health lab workflows: patient/order handling, specimen accessioning, results and validation, instrument interfaces, reporting and interoperability. Feature docs include some future roadmap items; pin release and verify exact modules.

**Nigerian product work:** Facility-specific test catalogue/pricing, NGN billing integration, validated reference ranges and laboratory approvals, analyser mapping, SMS/WhatsApp notifications with appropriate access, Nigeria reporting interfaces and resilient on-premise operation.

**Alternative / limitation:** SENAITE https://github.com/senaite/senaite.lims — GPL-2.0; Python/Plone/Zope, industrial/environmental/food/water testing strong fit. Meta-package last stable GitHub release 2.6.0 (2025-04-04), branch 2.x updated 27 July 2026, setup.py currently 2.7.0. Runtime/upgrade support needs assessment. Use whole distribution, not senaite.core alone.

**Maturity:** Established current repository since 2019; active 4 December 2026; stable 3.3.0 released 20 October 2026; default develop branch includes unreleased work.

**Evidence:** [OpenELIS-Global-2 licence](https://github.com/DIGI-UW/OpenELIS-Global-2/blob/develop/LICENSE); [openelis-global.org: features and functionality](https://openelis-global.org/features-and-functionality/); [openelis-global.org: getting started](https://openelis-global.org/getting-started/); [senaite/senaite.lims](https://github.com/senaite/senaite.lims); [www.senaite.com: www.senaite.com](https://www.senaite.com/).

#### 165. Clinic queue management

**Choice:** [OpenMRS O3 Service Queues](https://github.com/openmrs/openmrs-esm-patient-management) · **Licence:** MPL-2.0 with OpenMRS Healthcare Disclaimer; preserve notices/trademarks.

**Decision:** NATIVE within OpenMRS; implementation required. **Stack:** TypeScript/React frontend + Java OpenMRS backend; openmrs-module-queue; deploy full compatible O3 distribution.

**Documented foundation:** Patient registration/search, appointments, service queues, active visits; configurable queue statuses, priority and location-aware outpatient workflow.

**Nigerian product work:** Reception/triage/lab/pharmacy queues, ticket display and privacy-preserving tokens, assisted registration, local SMS/WhatsApp provider, LAN operation and HMO/cash billing integration. Clinical triage policy remains facility-defined.

**Alternative / limitation:** Jozdlm/clinic-queue-system and qms-opensource/queuemanagementsystem not preferred: first young May 2026 with README MIT claim but no detected license file; second Laravel last push 2022 and no detected license. Easy!Appointments is strong GPL appointment scheduling but is not a live clinic queue engine.

**Maturity:** Established ecosystem; patient management repo active 4 December 2026; service queue backend active 4 December 2026; not a standalone queue web app.

**Evidence:** [openmrs-esm-patient-management licence](https://github.com/openmrs/openmrs-esm-patient-management/blob/main/LICENSE.md); [openmrs/openmrs-module-queue](https://github.com/openmrs/openmrs-module-queue); [openmrs-module-queue licence](https://github.com/openmrs/openmrs-module-queue/blob/main/license-header.txt); [o3-docs.openmrs.org: configure service queues](https://o3-docs.openmrs.org/en-US/docs/configure-o3/configure-service-queues/).

#### 166. Transport terminal management for bus operators

**Choice:** [Lulan, with existing Evolve Fleetbase reused for dispatch](https://github.com/lulan-sh/lulan) · **Licence:** Apache-2.0 (Lulan); existing Fleetbase components AGPL as recorded in the Evolve product README.

**Decision:** INCUBATE specialist engine; no mature turnkey full terminal product verified. **Stack:** Rust API; PostgreSQL + Redis; Docker; own terminal/storefront/boarding UI required.

**Documented foundation:** README documents segment-aware seat inventory, soft holds, orders, fare rules, QR tickets and offline scan validation, manifests/refunds/admin API. Maintainer's concurrency/test claims not independently executed.

**Nigerian product work:** Counter POS, cash/transfer reconciliation, Paystack/Flutterwave adapter, terminal cashier/driver roles, departure loading, luggage and parcels, route-stage fares, passenger manifests, printer support and offline ticket-sale conflicts. Existing Fleetbase gives dispatch/fleet; it does not supply seat inventory/ticketing automatically.

**Alternative / limitation:** Popular ujjalacharya/dhan-gaadi (338 stars) lacks detected licence and last push 28 March 2023; reject as commercial base. OpenTicket official site links opentick40/Openticket which returned 404, so not verified/shortlisted.

**Maturity:** Created 5 July 2026, last push 20 September 2026;1 star / 0 forks at check; README explicitly pre-1.0/API changes; no GitHub stable release.

**Evidence:** [lulan licence](https://github.com/lulan-sh/lulan/blob/main/LICENSE); [lulan: README.md](https://github.com/lulan-sh/lulan/blob/main/README.md); [ujjalacharya/dhan-gaadi](https://github.com/ujjalacharya/dhan-gaadi); [openticket.uk: openticket.uk](https://openticket.uk/); [fleetbase/fleetbase](https://github.com/fleetbase/fleetbase).

#### 167. Parking management

**Choice:** [ParkHub PHP](https://github.com/nash87/parkhub-php) · **Licence:** MIT.

**Decision:** PILOT / LIMITED; no airport-grade validated turnkey base. **Stack:** Laravel 13/PHP 8.4 + React; MySQL/SQLite/PostgreSQL; Docker or VPS.

**Documented foundation:** Booking lifecycle, recurring reservations, guests, waitlists, parking lots/slots, occupancy, hourly/monthly pricing, administration and reports. README warns advanced check-in/pass/integration modules are optional/runtime-sensitive.

**Nigerian product work:** NGN and local payment providers, replace German VAT/plate/legal assumptions, cashier/shift reconciliation, cash and transfer, barrier and ANPR hardware, power/network interruption recovery, vehicle exit authorization and device integration.

**Alternative / limitation:** ParVer https://github.com/Splatcrafter/ParVer (MIT) is narrower employee spot sharing; explicit curriculum project, not public parking revenue/gates. Parkrr https://github.com/d0linger/Parkrr (MIT) is seasonal caravan/boat vehicle storage and German operator UI, wrong primary model for malls/airports. chenguoniuba-jpg/smart-parking-management (MIT) has a public corporate parking snapshot but explicitly excludes cameras, barriers and payment integration.

**Maturity:** Created February 2026; current API last push 11 September 2026;1 star / 0 forks; stable GitHub tag v5.1.0 exists, but small project maturity and deployment claims require evaluation.

**Evidence:** [parkhub-php licence](https://github.com/nash87/parkhub-php/blob/main/LICENSE); [parkhub-php: README.md](https://github.com/nash87/parkhub-php/blob/main/README.md); [Splatcrafter/ParVer](https://github.com/Splatcrafter/ParVer); [chenguoniuba-jpg/smart-parking-management](https://github.com/chenguoniuba-jpg/smart-parking-management); [d0linger/Parkrr](https://github.com/d0linger/Parkrr).

#### 168. Advertising billboard management

**Choice:** [Xibo Community CMS](https://github.com/xibosignage/xibo-cms) · **Licence:** AGPL-3.0 core; commercial licensing applies to some players/editions.

**Decision:** STRONG digital-signage component; GAP for full static-billboard business suite. **Stack:** PHP CMS + database; Docker; separate player applications.

**Documented foundation:** Digital content/layout management, scheduling/display assignments, advertising campaigns with targets, proof-of-play reporting. Official site says advertising functionality is in open-source core.

**Nigerian product work:** Static billboard asset/face registry, landowner leases, permit reminders, availability bookings, rate cards, invoicing, installation crews/photos and NGN collections must be custom or connected ERP workflows. Digital screen installation also needs power/connectivity support.

**Alternative / limitation:** ERPNext/Frappe custom outdoor-advertising module for static billboard commercial operations. upy/billboard is AGPL but README says work in progress and last push 2022; BharatiExpoads/BharatiExpoads is public but README explicitly Private/proprietary and prohibits unauthorized use, so exclude.

**Maturity:** Established repo since 2015; active 4 December 2026; current CMS tag 2026.11.88 released 27 November 2026.

**Evidence:** [xibosignage.com: advertising](https://xibosignage.com/advertising); [xibosignage.com: open source](https://xibosignage.com/open-source); [xibosignage.com: pricing](https://xibosignage.com/pricing); [upy/billboard](https://github.com/upy/billboard); [bharatiExpoads/BharatiExpoads](https://github.com/bharatiExpoads/BharatiExpoads); [frappe/erpnext](https://github.com/frappe/erpnext).

#### 169. Staff attendance management

**Choice:** [Frappe HR](https://github.com/frappe/hrms) · **Licence:** GPL-3.0.

**Decision:** STRONG native fit. **Stack:** Python/JavaScript Frappe; MariaDB/Redis; Vue PWA; Bench/Docker.

**Documented foundation:** Attendance/check-ins, shift schedules, late/early policies, leave, mobile geolocation, auto attendance from logs, biometric integration, configurable payroll.

**Nigerian product work:** Test actual biometric device, overnight shifts, local holidays, location controls and consent, overtime policy, NGN salary structure and Nigerian payroll rules if payroll sold. A global payroll engine is not pre-certified Nigerian payroll.

**Alternative / limitation:** Horilla https://github.com/horilla/horilla-hr — LGPL-2.1, Python/Django/PostgreSQL; attendance+biometrics, HR, leave and payroll; stable branch 2.0 / tag 2.4.0 released 10 November 2026, active 4 December 2026. Easier standalone Django option and dual amd64/arm64 Docker images; assess device integration.

**Maturity:** Established module spun out in 2022; active 4 December 2026; current latest-reported stable release v15.64.11 on 3 December 2026 (check compatibility rather than mixing arbitrary versions).

**Evidence:** [docs.frappe.io: auto attendance](https://docs.frappe.io/hr/auto-attendance); [horilla/horilla-hr](https://github.com/horilla/horilla-hr); [horilla-hr licence](https://github.com/horilla/horilla-hr/blob/2.0/LICENSE).

#### 170. Security guard management

**Choice:** [Frappe HR + custom guard operations module](https://github.com/frappe/hrms) · **Licence:** GPL-3.0 for base; determine custom-module obligations.

**Decision:** GAP for mature full suite; build on HR. **Stack:** Frappe HR/ERPNext plus mobile patrol/checkpoint client.

**Documented foundation:** Employees, shift assignments, attendance, leave and payroll foundation; client-site deployment remains custom work. QR checkpoints, verified patrol routes, missed-round escalation and incident control room are not claimed native.

**Nigerian product work:** Client/site contracts, roster relief guards, shift handover, QR/NFC checkpoints, offline patrol evidence, incidents/SOS, supervisor review, client reports, guard credential expiry and payroll/billing link.

**Alternative / limitation:** https://github.com/felmonon/GuardTrack — MIT, React/Express/TypeScript, geofence/session/checkpoint/offline logging reference; ARCHIVED with last push 24 March 2026, 0 stars, 22 commits. https://github.com/yashsc462/SecManage — MIT, 4 commits and last push 7 October 2024, basic guard staff/attendance CRUD. Both too weak for primary production platform.

**Maturity:** Mature workforce core, but guard-tour product itself would be new Evolve development.

**Evidence:** [felmonon/GuardTrack](https://github.com/felmonon/GuardTrack); [GuardTrack licence](https://github.com/felmonon/GuardTrack/blob/main/LICENSE); [yashsc462/SecManage](https://github.com/yashsc462/SecManage); [mfgbhatti/walinzi](https://github.com/mfgbhatti/walinzi); [vgpastor/patrol-tech-public](https://github.com/vgpastor/patrol-tech-public).

### Financial, legal and development organisations

#### 171. Debt collection management

**Choice:** [Frappe Lending](https://github.com/frappe/lending) · **Licence:** GPL-3.0.

**Decision:** Clone and localize; direct lender collections functionality exists. **Stack:** Python/JavaScript, Frappe + ERPNext, MariaDB/Redis.

**Documented foundation:** Delinquency buckets, automatically opened collection cases, agent assignment, promises to pay, activity logs, dunning email reminders, hardship/restructure. Confirmed Collection Case/Activity/Dunning doctypes exist in current develop source.

**Nigerian product work:** NGN repayment reconciliation; Nigerian PSP/bank integration; SMS/WhatsApp transport; suitable lawful collection policy and dispute process. External purchased debt portfolio/agency workflow not proven.

**Alternative / limitation:** apache/fineract — Apache-2.0, broader core banking platform; heavier integration.

**Maturity:** Last push 2026-12-04, nonarchived.

**Evidence:** [docs.frappe.io: collections management overview](https://docs.frappe.io/lending/collection/collections-delinquency-management/collections-management-overview); [docs.frappe.io: collection case](https://docs.frappe.io/lending/collection/collections-delinquency-management/collection-case); [lending licence](https://github.com/frappe/lending/blob/develop/license.txt); [fccpc.gov.ng: faqs](https://fccpc.gov.ng/about-us/faqs/); [apache/fineract](https://github.com/apache/fineract).

#### 172. Legal case management

**Choice:** [j-lawyer.org](https://github.com/jlawyerorg/j-lawyer-org) · **Licence:** AGPL-3.0.

**Decision:** Mature foundation but substantial localization; no turnkey Nigerian-law-firm clone verified. **Stack:** Java desktop client + Java/WildFly server, MySQL; installers for Windows/macOS/Linux.

**Documented foundation:** Legal case files, client/address management, documents, calendar/deadlines, time tracking, invoicing and communications.

**Nigerian product work:** German-centric UI/workflows/integrations; English localization must be assessed, Nigerian court names/templates, NGN billing, trust-account rules and deadline calendars; desktop-first UX modernization for web offering.

**Alternative / limitation:** mcatsim/LexNebulis — Apache-2.0, React/FastAPI/PostgreSQL Docker web app. Modern English product but small new project (created Feb 2026, 3 stars, last push May 2026); pilot only, security claims not independently tested. ArkCase LGPL-3.0 public app source last push July 2024, old Java 8 / Node documentation; not preferred.

**Maturity:** j-lawyer last push 2026-12-03; latest release returned by the GitHub API: 3.5.0.16, published 2026-04-27; nonarchived.

Treat j-lawyer as mature functional reference and conditional Java/desktop foundation. For an Evolve English web product, LexNebulis is a scoped audit/prototype candidate, not an assumed production-ready replacement.

**Evidence:** [j-lawyer-org licence](https://github.com/jlawyerorg/j-lawyer-org/blob/master/LICENSE); [jlawyerorg/j-lawyer-developer-quickstart](https://github.com/jlawyerorg/j-lawyer-developer-quickstart); [mcatsim/LexNebulis](https://github.com/mcatsim/LexNebulis); [www.j-lawyer.org: www.j lawyer.org](https://www.j-lawyer.org/).

#### 173. Grant management

**Choice:** [Hypha](https://github.com/HyphaApp/hypha) · **Licence:** BSD-3-Clause.

**Decision:** Strong clone candidate. **Stack:** Python Django/Wagtail, PostgreSQL, HTMX; Docker/self-host.

**Documented foundation:** Open funding calls, custom application forms, funding rounds, review workflow, internal/external reviewers, applicant/grantee communication, project management.

**Nigerian product work:** NGN budgets/award templates, local bank disbursement and financial reconciliation integration, donor-specific reports, grant milestones configured to institution. Not a bank/payment processor.

**Alternative / limitation:** CiviCRM/CiviGrant for organizations already running CiviCRM; lighter grant records.

**Maturity:** Last push 2026-12-04; stable v6.10.0 released 2026-11-27; named real adopters and maintainer in official README.

**Evidence:** [docs.hypha.app: docs.hypha.app](https://docs.hypha.app/); [hypha licence](https://github.com/HyphaApp/hypha/blob/main/LICENSE); [civicrm/civicrm-core](https://github.com/civicrm/civicrm-core).

#### 174. Beneficiary management

**Choice:** [OpenG2P Registry + Program](https://github.com/OpenG2P/openg2p-registry) · **Licence:** LGPL-3.0 for these two repos; other OpenG2P components may be MPL-2.0.

**Decision:** Strong domain foundation; substantial deployment/configuration, especially for small NGOs. **Stack:** Python/Odoo 17/PostgreSQL, modular multi-service deployment.

**Documented foundation:** Individual/household registries, deduplication, eligibility, program enrollment, entitlements/vouchers/cash/in-kind models, payment files, ODK imports, documentation and approvals; student model present.

**Nigerian product work:** State/LGA/address model, minimal and lawful identity collection, Nigerian payment rail adapter, offline enrollment process, NGO consent and safeguarding access rules. Do not assume NIN/BVN verification or local transfers are included.

**Alternative / limitation:** CiviCRM with CiviCase/custom fields for smaller organizations; OpenSPP for similar social protection programs.

**Maturity:** Registry last push 2026-11-21; Program 2026-11-17; nonarchived.

**Evidence:** [OpenG2P/openg2p-program](https://github.com/OpenG2P/openg2p-program); [docs.openg2p.org: program and beneficiary management system](https://docs.openg2p.org/1.2/platform/modules/program-and-beneficiary-management-system); [openg2p-documentation licence](https://github.com/OpenG2P/openg2p-documentation/blob/latest/license.md); [civicrm/civicrm-core](https://github.com/civicrm/civicrm-core).

#### 175. Membership management

**Choice:** [CiviCRM / CiviMember](https://github.com/civicrm/civicrm-core) · **Licence:** AGPL-3.0 with CiviCRM licensing exception.

**Decision:** Strong clone candidate. **Stack:** PHP/MySQL or MariaDB; CMS integration or supported standalone deployment.

**Documented foundation:** Membership types/fees, online signup/renewal, statuses, reminders, member access, donations, events, contacts, reports.

**Nigerian product work:** Paystack/Flutterwave or bank-transfer reconciliation; local chapter dues, professional renewal/CPD and member card workflow as required. Do not assume local processor included.

**Alternative / limitation:** admidio/admidio — GPL-2.0; simpler association/member administration, active.

**Maturity:** CiviCRM and Admidio last pushed 2026-12-04; nonarchived.

**Evidence:** [docs.civicrm.org: what is civimember](https://docs.civicrm.org/user/en/latest/membership/what-is-civimember/); [civicrm.org: licensing](https://civicrm.org/licensing); [admidio/admidio](https://github.com/admidio/admidio).

#### 176. Scholarship management

**Choice:** [Hypha adapted for scholarships](https://github.com/HyphaApp/hypha) · **Licence:** BSD-3-Clause.

**Decision:** Customize a credible existing foundation; no comparably mature dedicated end-to-end scholarship clone verified. **Stack:** Django/Wagtail/PostgreSQL.

**Documented foundation:** Applications, uploaded evidence, funding rounds, reviewer workflows, status and applicant communications.

**Nigerian product work:** Academic institution verification, CGPA/eligibility criteria, annual renewals/progress checks, sponsor allocation, school-fee disbursements and receipts. Submission management is not the full scholarship lifecycle.

**Alternative / limitation:** OpenG2P Program with student model for large recurring education benefit programs; small scholarship repositories found are less proven.

**Maturity:** Same active Hypha source; one shared upstream for grants and scholarships, not duplicate forks.

**Evidence:** [docs.hypha.app: docs.hypha.app](https://docs.hypha.app/); [OpenG2P/openg2p-program](https://github.com/OpenG2P/openg2p-program); [jotpalch/scholarship-system](https://github.com/jotpalch/scholarship-system).

### Enterprise, compliance and trade

#### 177. Franchise / multibranch management

**Choice:** [ERPNext](https://github.com/frappe/erpnext) · **Licence:** GPL-3.0.

**Decision:** Strong multibranch foundation; custom franchise-specific layer required. **Stack:** Python/JavaScript Frappe/MariaDB/Redis.

**Documented foundation:** Multiple legal entities, cost centers/accounting dimensions, warehouses, stock/POS, buying/selling, role permissions, financial reports.

**Nigerian product work:** Royalty calculations, franchise agreements and territories, brand audits, franchisee onboarding/portal. Branches within one company should use cost centers/dimensions/warehouses instead of artificial separate companies.

**Alternative / limitation:** savantly-net/franchise-manager is deprecated. Successor nexus-command is restricted company-size-dependent MIT/Elastic License 2.0; not an unrestricted OSS foundation for Evolve managed SaaS.

**Maturity:** ERPNext last push 2026-12-04; nonarchived.

**Evidence:** [docs.frappe.io: company setup](https://docs.frappe.io/erpnext/company-setup); [savantly-net/franchise-manager](https://github.com/savantly-net/franchise-manager); [nexus-command licence](https://github.com/savantly-net/nexus-command/blob/main/LICENSE).

#### 178. Quality management system

**Choice:** [ERPNext Quality Management](https://github.com/frappe/erpnext) · **Licence:** GPL-3.0.

**Decision:** Default Evolve manufacturing/QMS foundation; configure and extend the same ERPNext upstream. **Stack:** Python/JavaScript, Frappe + ERPNext, MariaDB/Redis.

**Documented foundation:** Incoming/outgoing/in-process inspections, inspection templates, non-conformance/corrective-action workflows, batch tracking, supplier quality and reports, integrated with stock and manufacturing.

**Nigerian product work:** Map industry-specific QA procedures and approval/evidence requirements; add specialized CAPA, controlled documents and training where the deployed ERPNext version is insufficient. Software does not itself confer ISO/SON/NAFDAC certification.

**Alternative / limitation:** C-realize/OpenQMS — AGPL-3.0-or-later, optional commercial license; dedicated .NET 8 / SQL Server QMS pilot for controlled SOPs, training and quality events. Adds another operating stack; not default for all factories.

**Maturity:** ERPNext API last push 2026-12-04; nonarchived. Alternate OpenQMS API last push 2026-11-28; nonarchived.

**Evidence:** [C-realize/OpenQMS](https://github.com/C-realize/OpenQMS); [www.c-realize.com: docs](https://www.c-realize.com/docs); [OpenQMS licence](https://github.com/C-realize/OpenQMS/blob/main/LICENSE); [docs.frappe.io: quality management](https://docs.frappe.io/erpnext/quality-management); [docs.frappe.io: quality inspection](https://docs.frappe.io/erpnext/quality-inspection).

#### 179. Electronic invoicing compliance

**Choice:** [ERPNext + Nigeria Compliance Via DigiTax](https://github.com/navariltd/Nigeria-Compliance-Via-DigiTax) · **Licence:** MIT connector; ERPNext GPL-3.0; external DigiTax service separate.

**Decision:** Strong Nigeria-specific integration candidate; provider-dependent, must complete sandbox/onboarding validation. **Stack:** Python/Frappe extension; README installation references version-16.

**Documented foundation:** NRS settings, reference tax codes, customer/item sync, sales invoice/credit note submission, payment status reconciliation, scheduled retries, integration logs and signing metadata.

**Nigerian product work:** DigiTax account/API credentials and applicable service terms, a supported ERPNext version, current NRS Tax ID/schema requirements, successful sandbox testing and required onboarding, plus validated failure/retry policies. A cloned connector alone does not establish regulatory compliance or provider certification.

**Alternative / limitation:** Direct NRS API self-integration is allowed by current portal but requires building/validating your connector; no full unrestricted standalone Nigerian clearance backend verified.

**Maturity:** Last push 2026-10-12; 4 stars; nonarchived; actual MIT license file read (template copyright placeholders).

**Evidence:** [Nigeria-Compliance-Via-DigiTax licence](https://github.com/navariltd/Nigeria-Compliance-Via-DigiTax/blob/develop/license.txt); [docs.navari.co.ke: nigeria compliance](https://docs.navari.co.ke/nigeria-compliance/introduction/nigeria-compliance); [einvoice.nrs.gov.ng: einvoice.nrs.gov.ng](https://einvoice.nrs.gov.ng/); [einvoice.nrs.gov.ng: changelog](https://einvoice.nrs.gov.ng/changelog); [frappe/erpnext](https://github.com/frappe/erpnext).

#### 180. Import/export management

**Choice:** [FinByz EXIM for ERPNext](https://github.com/finbyz/exim) · **Licence:** GPL-3.0 according to actual license.txt and README; GitHub metadata NOASSERTION.

**Decision:** Good trade documentation foundation; heavy Nigerian customs localization required. **Stack:** Python/JavaScript Frappe/ERPNext, version-15 branch.

**Documented foundation:** Proforma/commercial invoices, packing lists, ports/Incoterms, LC contract terms, export documentation, forward FX contracts, license/benefit tracking.

**Nigerian product work:** Many tax/export features target India (RoDTEP, duty drawback, advance authorization). Replace with Nigerian Form M/PAAR/NXP and clearing workflows; B'Odogwu exchange needs authorized integration. README install command points to exim_app although actual repo/app is exim; verify installation against selected tag.

**Alternative / limitation:** AgileShift/cargo_management — AGPL-3.0; active QuickBox/parcel freight forwarding, warehouse receipts/shipment invoicing, but several selling/purchasing integrations marked work in progress. logiic-ltd/customs MIT has actual declaration framework but last push March 2025 and unverified Nigeria support.

**Maturity:** FinByz last push 2026-12-03; nonarchived; actual code directories inspected.

**Evidence:** [exim licence](https://github.com/finbyz/exim/blob/version-15/license.txt); [AgileShift/cargo_management](https://github.com/AgileShift/cargo_management); [bodogwu.customs.gov.ng: bodogwu.customs.gov.ng](https://bodogwu.customs.gov.ng/); [customs.gov.ng: customs valuation](https://customs.gov.ng/rules-guidelines/customs-valuation); [logiic-ltd/customs](https://github.com/logiic-ltd/customs).

## Licence and product-scope decisions that affect Evolve

**MicroRealEstate:** its current [Sustainable Use License v2.0](https://github.com/microrealestate/microrealestate/blob/main/LICENSE.md) restricts use to personal/private/noncommercial purposes, with a five-unit individual-landlord threshold. Commercial hosting and inclusion in a paid offering require a separate agreement. Historical MIT code is a different maintenance decision; it does not license current code for Evolve SaaS.

**Atlas CMMS:** the [upstream README](https://github.com/Grashjs/cmms) identifies AGPL core licensing but says commercial licensing is required for white labelling, custom branding and advanced features. Treat branded commercialization as conditional, rather than assuming an AGPL label alone settles every offered component or branding term.

**openMAINT:** its [official licence page](https://www.openmaint.org/en/download/license) requires retaining a clickable openMAINT logo. The [product page](https://www.openmaint.org/en/home) lists mobile and self-service portal access among subscription benefits.

**Xibo:** the CMS is AGPL open source; the [open-source policy](https://xibosignage.com/open-source) and [pricing](https://xibosignage.com/pricing) distinguish player platforms. Some Android, webOS and Tizen player options are commercial. Digital-signage scheduling also does not cover the entire static billboard leasing and invoicing business.

**Public code without a licence:** public visibility is insufficient evidence of permission for commercial redistribution. Several water, bus, mortuary and fish-farm candidates were excluded or limited for this reason. The Nigerian waste prototype has a README/MIT versus actual GPL-3.0 file discrepancy.

MIT, BSD and Apache components generally offer flexible commercial reuse subject to their notices and applicable conditions. GPL and AGPL also permit commercial use; their source-availability requirements must be respected. See the [OSI FAQ](https://opensource.org/faq) and [GNU licence FAQ](https://www.gnu.org/licenses/gpl-faq.html). GPL/AGPL components require a deliberate distribution and source-availability model; AGPL network-use obligations matter for modified hosted services. Preserve actual component licences and trademarks rather than replacing notices with an Evolve licence. A software installation does not itself establish Nigerian regulatory compliance, laboratory accreditation or ISO certification.

## Maintenance snapshot

Push and release metadata were checked through GitHub on 4 December 2026; repository and release links are supplied in the category findings. Observed pushes/releases may include documentation or dependency changes. Pin reviewed compatible releases rather than combining arbitrary development branches.

| Foundation | Observed activity/release | Practical implication |
|---|---|---|
| ERPNext | 2026-12-04 push | Shared manufacturing, maintenance, QMS and multibranch base; align Frappe app versions. |
| Condo | 2026-12-04 push | Established estate base; Node/PostgreSQL/Redis operating stack. |
| farmOS | 2026-12-03 push; 3.5.12 released 2026-11-27 | Use reviewed stable release; default 4.x is development. |
| VisitorPortal | 2026-10-23 push | Young student-origin product; pilot and harden. |
| Cluckwork | 2026-12-04 push; v1.2.1 released 2026-11-23 | Young dedicated egg/layer product; broader poultry scope incomplete. |
| OpenProject | Active 2026-12-04; v18.0.1 released 2026-12-03 | Established planning foundation; check edition-specific features. |
| OpenELIS Global | Active 2026-12-04; 3.3.0 released 2026-10-20 | Clinical lab base; distinguish released functions from roadmap. |
| OpenMRS O3 queues | Frontend and queue backend active 2026-12-04 | Deploy compatible full distribution, not a frontend folder alone. |
| Frappe HR | Active 2026-12-04; v15.64.11 reported 2026-12-03 | Choose a stable branch compatible with the chosen ERPNext version. |
| Hypha | 2026-12-04 push; v6.10.0 released 2026-11-27 | One funding application base for grants and scholarships. |
| OpenG2P | Registry push 2026-11-21; Program 2026-11-17 | Multiple components and licences; larger deployment footprint. |
| CiviCRM | 2026-12-04 push | Established membership/nonprofit ecosystem. |
| Frappe Lending | 2026-12-04 push | Collections code verified in develop; confirm selected release contains it. |
| j-lawyer.org | 2026-12-03 push; latest GitHub release returned at review: 3.5.0.16, dated 2026-04-27 | Mature Java/desktop system with substantial German localization. |
| OpenQMS | 2026-11-28 push | Dedicated pilot; adds .NET/SQL Server operations. |
| Nigeria Compliance via DigiTax | 2026-10-12 push | Small provider-dependent connector; verify version and sandbox onboarding. |
| FinByz EXIM | 2026-12-03 push; version-15 default branch | India-specific trade workflows and install/version details need adaptation. |
| Lulan | 2026-09-20 push; pre-1.0, no stable release verified | Research/pilot engine, not complete transport terminal UI. |
| ParkHub PHP | 2026-09-11 push; v5.1.0 tag reported | Small project; hardware, revenue and offline integration unvalidated. |

## Suggested Evolve implementation order

1. **Shared business core:** compatible ERPNext and HR releases for manufacturing, maintenance, QMS, workforce and multibranch operations. Add Frappe Lending specifically for credit and debt-collection products, after confirming that the selected release includes the required collections features.
2. **Property and institutions:** Condo, Hypha and CiviCRM provide distinct estate, funding and membership products. Local payments and communications still need integration.
3. **Industry specialists:** farmOS, OpenProject, OpenELIS and OpenMRS; choose SENAITE separately for industrial/water laboratories.
4. **Pilots:** VisitorPortal, Cluckwork, BuildSuite, OpenQMS, LexNebulis, ParkHub and Lulan, against actual customer workflows.
5. **Custom verticals:** funeral, mortuary, waste operations, guard patrols and static billboard commercial administration, using established records/billing/dispatch foundations.

Keep one upstream baseline per shared platform and separate Evolve extensions/configuration by product. Maintain source URL, pinned revision, licence and notices with each imported component. This research did not clone additional projects or modify the Evolve repository.
