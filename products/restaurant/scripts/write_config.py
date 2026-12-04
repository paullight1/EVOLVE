#!/usr/bin/env python3
"""Generate a private runtime config from environment; never log credentials."""
import configparser
import os
import re
import time
from pathlib import Path
import psycopg2


def main():
    required = ("EVOLVE_DB_PASSWORD", "EVOLVE_MASTER_PASSWORD")
    for name in required:
        value = os.environ.get(name, "")
        if len(value) < 20 or value.startswith("replace-"):
            raise SystemExit(f"Set {name} to a random value of at least 20 characters.")
    db_name = os.environ.get("EVOLVE_DB_NAME", "evolve_restaurant")
    if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,62}", db_name):
        raise SystemExit("EVOLVE_DB_NAME must be a simple database identifier.")
    host = os.environ.get("EVOLVE_DB_HOST", "db")
    user = os.environ.get("EVOLVE_DB_USER", "evolve")
    config = configparser.ConfigParser(interpolation=None)
    config["options"] = {
        "addons_path": "/opt/evolve/odoo/addons,/opt/evolve/addons",
        "data_dir": "/var/lib/odoo",
        "admin_passwd": os.environ["EVOLVE_MASTER_PASSWORD"],
        "db_host": host,
        "db_port": "5432",
        "db_user": user,
        "db_password": os.environ["EVOLVE_DB_PASSWORD"],
        "db_name": db_name,
        "dbfilter": "^" + re.escape(db_name) + "$",
        "list_db": "False",
        "proxy_mode": os.environ.get("EVOLVE_PROXY_MODE", "False"),
        "http_interface": "0.0.0.0",
        "http_port": "8069",
    }
    path = Path("/tmp/evolve-restaurant.conf")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, "w") as stream:
        config.write(stream)
    for attempt in range(30):
        try:
            connection = psycopg2.connect(host=host, port=5432, user=user,
                password=os.environ["EVOLVE_DB_PASSWORD"], dbname="postgres", connect_timeout=3)
            connection.close()
            return
        except psycopg2.OperationalError:
            if attempt == 29:
                raise SystemExit("Database did not become ready. Check host and credentials.") from None
            time.sleep(2)


if __name__ == "__main__":
    main()
