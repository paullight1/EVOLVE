#!/usr/bin/env python3
"""Inspect the Evolve product catalogue without installing any application."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["list", "show"])
    parser.add_argument("product", nargs="?")
    args = parser.parse_args()
    catalog = json.loads((ROOT / "catalog/products.json").read_text())
    products = catalog["products"]
    if args.command == "list":
        for product in products:
            print(f"{product['priority']:2}. {product['id']:<22} {product['name']:<24} {product['directory']}")
        return
    if not args.product:
        parser.error("show requires a product ID, for example evolvehotel")
    product = next((p for p in products + catalog["additional_existing_products"]
                    if p["id"] == args.product), None)
    if product is None:
        parser.error(f"unknown product ID: {args.product}")
    print(json.dumps(product, indent=2))
    print(f"\nSetup guide: {ROOT / product['readme']}")


if __name__ == "__main__":
    main()
