#!/bin/sh
set -eu
python3 /opt/evolve/bin/write_config.py
if [ "${1:-}" = initialize ]; then
  python3 - <<'PYVALIDATE'
import os
if len(os.environ.get('EVOLVE_ADMIN_PASSWORD', '')) < 20 or os.environ.get('EVOLVE_ADMIN_PASSWORD', '').startswith('replace-') or '@' not in os.environ.get('EVOLVE_ADMIN_EMAIL', ''):
    raise SystemExit('Set EVOLVE_ADMIN_EMAIL and a random EVOLVE_ADMIN_PASSWORD before initialization.')
PYVALIDATE
  python3 /opt/evolve/odoo/odoo-bin --config=/tmp/evolve-restaurant.conf --init=evolve_restaurant --without-demo=all --stop-after-init
  python3 /opt/evolve/odoo/odoo-bin shell --config=/tmp/evolve-restaurant.conf --no-http < /opt/evolve/bin/initialize_admin.py
else
  exec python3 /opt/evolve/odoo/odoo-bin --config=/tmp/evolve-restaurant.conf "$@"
fi
