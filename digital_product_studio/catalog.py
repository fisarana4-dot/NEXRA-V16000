import json
from pathlib import Path

CATALOG = Path("product_catalog.json")
def load_catalog():
    if not CATALOG.exists():
        return []
    return json.loads(CATALOG.read_text())

def add_product(product):
    items = load_catalog()
    if any(p["id"] == product["id"] for p in items):
        return "DUPLICATE"
    items.append(product)
    CATALOG.write_text(json.dumps(items, indent=2))
    return "ADDED"

def list_products():
    return load_catalog()
