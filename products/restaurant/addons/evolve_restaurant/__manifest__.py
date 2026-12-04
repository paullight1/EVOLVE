# Copyright (c) 2026 Evolve. SPDX-License-Identifier: LGPL-3.0-or-later
{
    "name": "Evolve Restaurant",
    "summary": "Evolve restaurant operations, table service, POS and stock workspace",
    "version": "20.0.1.0.0",
    "category": "Sales/Point of Sale",
    "author": "Evolve",
    "license": "LGPL-3",
    "depends": ["web", "point_of_sale", "pos_restaurant", "stock", "purchase_stock"],
    "data": ["views/branding.xml"],
    "assets": {
        "web.assets_backend": [
            "evolve_restaurant/static/src/css/brand.css",
            "evolve_restaurant/static/src/js/brand_service.js",
        ],
        "web.assets_frontend": ["evolve_restaurant/static/src/css/brand.css"],
        "point_of_sale._assets_pos": [
            "evolve_restaurant/static/src/css/brand.css",
            "evolve_restaurant/static/src/xml/navbar.xml",
        ],
    },
    "application": True,
    "installable": True,
    "auto_install": False,
}
