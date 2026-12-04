# Evolve Cooperative changes

Imported on 4 December 2026. Exact upstream commits and licence hashes are in `server/UPSTREAM.json` and `web/UPSTREAM.json`. Apache Fineract server source is unchanged. Mifos Web App files modified by Evolve retain their original MPL-2.0 licence.

## User-facing identity

- Evolve Cooperative application name in every included translation, browser title, navigation and installed web-app manifest.
- Original Evolve logo, icon and green Material palette; Evolve login positioning and footer identity.
- Visible Mifos and Apache Fineract attribution and a link to corresponding source/licences on the login screen.
- Customer/tenant logo overrides remain supported. Fallback logos use Evolve identity.

## Configuration and packaging

- Development and production defaults use the application's own origin, rather than listing public demonstration servers. The optional server switch is disabled by default.
- The development proxy sends `/fineract-provider` to the local backend, rather than the upstream sample API.
- A fixed backend ignores saved browser server selections. The web Docker Compose example requires an explicit backend origin and no longer injects public demonstration servers.
- `version.js` uses the pinned upstream metadata or an explicit Evolve build commit. Source snapshots and Docker builds do not require nested Git metadata.
- Original component selectors, translation keys, API paths and backend namespaces are preserved.

## Version decision

The latest published Mifos Web App release explicitly supports Fineract **1.14.0**. This import deliberately uses that matched pair. Fineract 1.16.1 was identified during research, but has not been qualified with this front end. This is an imported development foundation; upgrade/security review, database migration, accounting and end-to-end financial workflows are deployment gates. A source import is not approval to run an older backend with live financial data.
