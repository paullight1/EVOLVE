# Evolve Marketplace

Evolve Marketplace runs the Mercur buyer storefront, seller dashboard, operator dashboard and Medusa API. The apps share the same marketplace data. The buyer homepage lists live categories by region URL and links to the seller workspace. Sellers with multiple shops can filter their store list by name or handle and retry failed selections.

The source is Mercur v2.4.1, commit `fd4e5a3e311fe1d39596f6b53c5e729a65ff2d4d`, including its MIT license, sample data, tests and Bun workspace. This stable release includes the compatible storefront in the same checkout. The lockfile’s local Mercur dependency declarations match the release’s 2.4.1 manifests. The CLI bundles the route map generated from this checkout. Set `MERCUR_ROUTES_MANIFEST_URL` to use a different manifest. [Upstream source](https://github.com/mercurjs/mercur/tree/fd4e5a3e311fe1d39596f6b53c5e729a65ff2d4d) · [License](LICENSE)

## Install and build

Run the following in `products/marketplace` with Node 24 and Bun 1.4.5. The dashboard hosts use Vite and the buyer app uses Next.js.

```sh
bun install --frozen-lockfile
bun run build --concurrency=2
(cd apps/admin-test && bun x vite build)
(cd apps/vendor && bun x vite build)
(cd apps/api && bun x medusa build)
```

## Run a local marketplace

Start PostgreSQL and Redis. These Docker examples bind the development services to loopback and retain PostgreSQL data in a volume.

```sh
docker run -d --name evolve-marketplace-db -p 127.0.0.1:5446:5432 \
  -v evolve-marketplace-db:/var/lib/postgresql/data \
  -e POSTGRES_DB=marketplace -e POSTGRES_PASSWORD=marketplace postgres:16-alpine
docker run -d --name evolve-marketplace-redis -p 127.0.0.1:6386:6379 redis:7.2.4-alpine
cp apps/api/.env.example apps/api/.env
cp apps/storefront/.env.template apps/storefront/.env.local
node --input-type=module <<'JS'
import { appendFileSync } from 'node:fs'
import { randomBytes } from 'node:crypto'
const secret = () => randomBytes(32).toString('hex')
const revalidation = secret()
appendFileSync('apps/api/.env', `JWT_SECRET=${secret()}\nCOOKIE_SECRET=${secret()}\nSTOREFRONT_REVALIDATE_SECRET=${revalidation}\n`)
appendFileSync('apps/storefront/.env.local', `\nREVALIDATE_SECRET=${revalidation}\n`)
JS
(cd apps/api && bun x medusa db:migrate && bun run seed)
```

The seed creates several demo sellers, a catalog, inventory and a publishable store key. Set the buyer app’s key from the development database.

```sh
STORE_KEY=$(docker exec evolve-marketplace-db psql -U postgres -d marketplace -Atc \
  "select token from api_key where type = 'publishable' and deleted_at is null order by created_at limit 1")
test -n "$STORE_KEY" && sed -i "s/^NEXT_PUBLIC_MEDUSA_PUBLISHABLE_KEY=.*/NEXT_PUBLIC_MEDUSA_PUBLISHABLE_KEY=$STORE_KEY/" apps/storefront/.env.local
```

Start each app in its own terminal from the marketplace directory.

| App | Command | Local address |
| --- | --- | --- |
| API | `cd apps/api && bun run dev` | http://localhost:9000/health |
| Buyer storefront | `cd apps/storefront && bun run dev` | http://localhost:3000/de |
| Seller workspace | `cd apps/vendor && bun run dev` | http://localhost:7002 |
| Operator dashboard | `cd apps/admin-test && bun run dev` | http://localhost:7001 |

Sign in to the seeded seller with `seller@mercur.dev` and `supersecret` on the local development instance. To create an operator account, run `cd apps/api && bun x medusa user -e you@example.com -p "$ADMIN_PASSWORD"` with your chosen password in that environment variable. Real Stripe payments and payouts require the connector credentials listed in [the Stripe plugin instructions](packages/plugins/stripe-connector/README.md).

## Checks

Run `bun run test:unit` for the repository’s Jest unit suite. HTTP integration tests additionally use PostgreSQL and Redis with `DB_HOST`, `DB_PORT`, `DB_USERNAME`, `DB_PASSWORD` and `REDIS_URL` as configured in [Mercur’s integration workflow](.github/workflows/integration-tests.yml).

## Package the applications

The build commands above produce static dashboard files in `apps/admin-test/dist` and `apps/vendor/dist`, and compiled API code in `apps/api/.medusa/server`. To archive each output after building, run these commands from the marketplace workspace.

```sh
tar -czf /tmp/evolve-marketplace-admin.tgz -C apps/admin-test/dist .
tar -czf /tmp/evolve-marketplace-seller.tgz -C apps/vendor/dist .
tar -czf /tmp/evolve-marketplace-api.tgz -C apps/api/.medusa/server .
```

Serve each dashboard at the root of a separate origin with fallback to `index.html`. Set `VITE_MERCUR_BACKEND_URL` before building the hosts for an external API. The API archive needs Node, the installed workspace dependencies and built Mercur plugins, database migrations, PostgreSQL, Redis and the API environment. Run it in the installed, built workspace with `(cd apps/api/.medusa/server && bun run start)` after providing the API environment to that process.

Configure the target backend and publishable key before the buyer production build. Public Next.js variables and catalog data are used at build time. This command prepares the standalone server and copies the public assets, including the release’s product photos. Run it from the marketplace workspace.

```sh
(cd apps/storefront && bun run build)
buyer=apps/storefront/.next/standalone/apps/storefront
mkdir -p "$buyer/.next"
cp -RL apps/storefront/public "$buyer/public"
cp -R apps/storefront/.next/static "$buyer/.next/static"
PORT=3000 HOSTNAME=0.0.0.0 node "$buyer/server.js"
```

Keep the whole `apps/storefront/.next/standalone` directory when moving this server. Configure private variables on the destination, and exclude local dotenv files from distributed archives.

## Verified on the imported release

- The frozen install and all 13 Turbo build tasks completed under Node 24 and Bun 1.4.5. Both Vite hosts and the Medusa API compiled. The final buyer production build prerendered 189 entries against the seeded database.
- A clean local migration and seed created five sellers and 50 products. A synthetic guest bought offers from two sellers through the public Store API. Per-seller shipping and the manual payment session produced one order group with two seller orders. In Chromium, a buyer selected Sole Society’s €279 wallet offer, added it to the cart, and opened the populated cart. The production homepage displayed the selected shipping country and four bundled product photos.
- All seven API client tests and all six dashboard route-structure checks passed. The complete core unit run passed 182 of 193 tests. Nine route-coverage and code-generation mock failures reproduced against the original release with its original CLI. A workflow timeout also reproduced upstream. On retry with `MEDUSA_DISABLE_TELEMETRY=1` and `--testTimeout=120000`, the workflow and patch-load suites both passed. Both dashboard translation schema checks reported the same discrepancies on the original release.
- The buyer’s separate `(cd apps/storefront && bun x tsc --noEmit)` check reports 74 diagnostics. All 74 also occur on the original release under the comparison install. Next’s upstream production configuration skips this type check.
