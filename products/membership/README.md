# Evolve Membership

Category **175**. Product ID: **evolvemembership**.

Evolve Membership imports the full **CiviCRM 6.21.0** core source for contacts, membership types, renewals, contributions, events and organization relationships. The exact commit, licence and source inventory are recorded in [core/UPSTREAM.json](core/UPSTREAM.json).

## Evolve identity

The native extension in `extensions/org.evolve.membership/` supplies the Evolve Membership logo, page-title identity and green theme through CiviCRM’s page/form resource hooks. It adds a brand strip within the CRM application while retaining CiviCRM attribution and all existing page content. CiviCRM core remains byte-identical to the selected upstream release.

## Setup

1. Prepare a compatible PHP/MySQL environment and follow the pinned source’s [installation guide](core/README.md). CiviCRM can use its supported standalone distribution or a supported CMS integration. The core source alone does not include every CMS/distribution dependency; install dependencies and build assets according to that distribution’s guide.
2. Configure the resulting installation to use this imported core tree. Follow CiviCRM’s source/developer installation procedure when using the Git source rather than a prebuilt release package.
3. Copy `extensions/org.evolve.membership` into the installation’s configured extensions directory. Refresh **Administer → System Settings → Extensions** and enable **Evolve Membership**. Clear CiviCRM caches. With CiviCRM CLI configured, the equivalent is `cv ext:enable org.evolve.membership` followed by `cv flush`.
4. Set the organization name and customer-facing sender details to the customer’s actual organization. Create membership types, dues, renewal rules, permissions, receipts and mail configuration.

The product’s logo is also available at [branding/logo.svg](branding/logo.svg). A host CMS has its own website branding; configure that separately if the selected distribution uses one.

## Nigeria adaptation and acceptance

Use NGN and Africa/Lagos, configure local address fields, membership periods, renewal notices, receipt numbering and bank-transfer reconciliation. Paystack/Flutterwave and WhatsApp integrations are not included or enabled by this import. Verify payment-provider extensions and their terms separately.

The source import retains AGPL and CiviCRM’s permitted-exception notices. The original Evolve extension is AGPL-compatible. Syntax, resource paths and source provenance were checked; PHP dependencies, CMS installation, registration, renewals, actual payments and email delivery have not been executed here.
