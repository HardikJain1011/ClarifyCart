"""Stage 5: one-line 'why this' + the list of assumptions the user can correct."""

def explain(item, slots, preds):
    bits = []
    for t in slots["explicit_tags"]:
        if t in item["tags"]: bits.append(t.replace("-", " "))
    for p in preds["tags"]:
        if p["tag"] in item["tags"]: bits.append(f"{p['tag'].replace('-', ' ')} (inferred)")
    if preds["max_price"]: bits.append(f"₹{item['price']:,} ≤ ₹{preds['max_price']['value']:,}")
    if slots["brand"] and item["brand"] == slots["brand"]: bits.append(f"brand {item['brand']}")
    bits.append(f"rated {item['rating']}★")
    return "; ".join(bits)

def assumptions(slots, preds):
    a = []
    if preds["max_price"] and preds["max_price"]["conf"] < 1:
        a.append(f"Budget ≈ ₹{preds['max_price']['value']:,} ({preds['max_price']['why']})")
    for p in preds["tags"]:
        a.append(f"Prefer {p['tag'].replace('-', ' ')} ({p['why']}, confidence {p['conf']:.0%})")
    if not preds["max_price"]:
        a.append("No budget cap applied; ranked by fit and rating")
    return a
