# Fleetbase 0.9.0 supplies FrankenPHP, extensions and locked Composer packages.
FROM fleetbase/fleetbase-api:v0.9.0@sha256:abb080416e9859590c1ff889fa19a3f3b5ddecf1b44b52f5487257610a1508ee

WORKDIR /fleetbase/api
COPY --chown=www-data:www-data api/ ./
COPY --chown=www-data:www-data packages/core-api/ vendor/fleetbase/core-api/
COPY --chown=www-data:www-data packages/fleetops/server/ vendor/fleetbase/fleetops-api/server/
COPY --chown=www-data:www-data packages/customer-portal/server/ vendor/fleetbase/customer-portal-api/server/
RUN su www-data -s /bin/sh -c 'composer install --no-dev --no-scripts --optimize-autoloader && php artisan package:discover --ansi'
