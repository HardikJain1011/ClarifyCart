import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load_catalog(path=None):
    with open(path or os.path.join(ROOT, "data", "catalog.json"), encoding="utf-8") as f:
        return json.load(f)

def percentile(vals, p):
    s = sorted(vals)
    i = p * (len(s) - 1)
    lo = int(i)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (i - lo)

def category_items(catalog, cat):
    return [x for x in catalog if x["category"] == cat]

def category_prices(catalog, cat):
    return [x["price"] for x in category_items(catalog, cat)]

def tag_vocab(catalog, cat=None):
    items = catalog if cat is None else category_items(catalog, cat)
    return sorted({t for x in items for t in x["tags"]})
