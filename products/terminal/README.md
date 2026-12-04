# Evolve Terminal

Evolve Terminal imports **Lulan**, an Apache-2.0 headless transit reservation engine, at the exact snapshot in [`source/UPSTREAM.json`](source/UPSTREAM.json). Source is in [`source/`](source). This early-stage engine supplies segment-aware seat inventory, holds, orders, tickets and related APIs; it does not include a complete Nigerian bus-terminal operator interface.

## Branding delivered

The actual served `/openapi.json` title is **Evolve Terminal API**, and `/docs` uses **Evolve Terminal API reference**. Evolve wordmark/icon and deployment-profile assets are supplied. Rust crate names, API paths, environment-variable names and SDK identifiers remain compatible with upstream.

## Run

Follow [`source/QUICKSTART.md`](source/QUICKSTART.md) and [`source/README.md`](source/README.md) to build the imported Rust source with PostgreSQL and Redis. The quickstart's seeded routes are Philippine demonstration data, and its default fake payment provider captures without taking money. Configure a real deployment independently; do not interpret the demo as Nigerian ticket sales.

Build counter POS, boarding/terminal UI, cashier/driver roles, cash/transfer reconciliation, Paystack/Flutterwave adapter, luggage/parcels, passenger manifests, printer support and offline-sale conflict handling as required. Existing [Evolve Delivery](../delivery/README.md) provides a separate Fleetbase foundation for dispatch; no automatic integration is claimed.

The pinned OpenAPI JSON, API-reference identity, source inventory and licence hash were checked. Rust compilation, database migrations, payment execution and operator workflows were not run. No production deployment was performed.
