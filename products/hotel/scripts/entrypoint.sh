#!/bin/sh
set -eu
admin_path="${EVOLVE_ADMIN_PATH:-hotel-admin}"
case "$admin_path" in *[!A-Za-z0-9_-]*|'') echo 'Invalid EVOLVE_ADMIN_PATH' >&2; exit 1;; esac
if [ -f /var/www/html/config/evolve_installation.lock ]; then
  mkdir -p /var/lib/evolve
  if [ -d /var/www/html/install-dev ]; then mv /var/www/html/install-dev /var/lib/evolve/installer-disabled; fi
  if [ -d /var/www/html/admin-dev ] && [ "$admin_path" != admin-dev ]; then mv /var/www/html/admin-dev "/var/www/html/$admin_path"; fi
fi
exec docker-php-entrypoint "$@"
