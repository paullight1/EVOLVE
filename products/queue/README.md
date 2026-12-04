# Evolve Queue

Evolve Queue imports the **OpenMRS O3 patient-management frontend** and **OpenMRS queue backend module** into [`frontend/`](frontend) and [`backend/`](backend). They are pinned snapshots recorded in their `UPSTREAM.json` files. MPL-2.0 terms and the OpenMRS Healthcare Disclaimer are preserved.

## Branding delivered

The actual service-queues configuration defaults name the dashboard **Evolve Queue**. [`branding/frontend-config.json`](branding/frontend-config.json) supplies the equivalent native deployment override for `@openmrs/esm-service-queues-app`. Merge it into the complete O3 distribution's frontend configuration. Evolve logo/icon assets are supplied for the distribution's shell-branding setup. This module import does not change the name or logo of an independently installed OpenMRS shell.

## Installation boundary

These are modules, **not a complete standalone hospital application**. Provision a compatible OpenMRS O3 backend/distribution, install/build the queue module and patient-management microfrontends using their upstream READMEs, and configure location/queue/status/priority concept UUIDs for that installation. The backend snapshot identifies as `3.2.0-SNAPSHOT`; qualify it with your chosen distribution before production. The frontend's framework dependencies include `next`; the source commit is pinned but package resolution and full-stack compatibility remain to be qualified.

Nigeria implementation includes reception/triage/lab/pharmacy service queues, privacy-preserving ticket displays, assisted registration, local messaging providers and HMO/cash-billing integration. Clinical triage priorities remain facility-defined; no automated clinical prioritisation was added.

Source/license/configuration checks passed. No OpenMRS database, O3 distribution or browser workflow was started, and no live-patient validation was performed.
