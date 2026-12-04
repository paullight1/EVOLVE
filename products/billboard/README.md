# Evolve Billboard

Evolve Billboard imports **Xibo Community CMS 2026.11.88** for digital advertising displays and signage. The tracked source, AGPL-3.0-or-later licence and original notices are retained in [`source/`](source). Exact provenance is in [`source/UPSTREAM.json`](source/UPSTREAM.json).

## Branding delivered

Xibo's native `library/brand` mechanism supplies the Evolve product name, application name, wordmarks/icons, green palette and a corresponding-source link. Licence/login notices remain enabled. The configuration uses the fields implemented by the pinned `BrandService`; it does not depend on paid player code.

## Prepare and build

From this product directory:

```sh
python3 prepare_brand.py
cd source
cp .env.template .env
# Configure your database credentials, ports and deployment settings.
docker compose -f docker-compose.yml -f ../compose.evolve.yml up --build -d
```

`prepare_brand.py` seeds the native library/brand volume and refuses to overwrite different existing customer branding. The Compose override builds the imported source and uses the Evolve image/project name. The remaining database, messaging and player services follow upstream requirements. Preserve the source link and AGPL notices when deploying modifications.

## Scope and Nigeria work

This foundation handles **digital signage**, scheduling and display content. Static billboard face inventory, landowner leases, permit expiry, availability bookings, rate cards, invoicing, installation evidence and NGN collections require a separate ERP/domain extension. Player licensing varies; commercial Android/player products were not copied. Power and connectivity behaviour must be validated at each installation.

Source/licence inventories, native branding schema fields, JSON/SVG/Compose syntax and the non-overwriting preparation helper were checked. PHP/database/container/player and proof-of-play workflows were not run. No production deployment was performed.
