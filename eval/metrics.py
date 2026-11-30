def relevant(item, exp):
    if item["category"] != exp["category"] or item["price"] > exp["max_price"]: return False
    if any(t not in item["tags"] for t in exp.get("required_tags", [])): return False
    return not exp.get("brand") or item["brand"] == exp["brand"]

def score(rows, catalog):
    """rows: [{'expected':..., 'items':[...], 'asked':bool}] -> metrics dict.
    nP@5 = relevant-in-top5 / min(5, #relevant in catalog); Hit@1 = top result satisfies every constraint."""
    np5, hit1, asked = [], [], 0
    for r in rows:
        total = sum(relevant(x, r["expected"]) for x in catalog)
        top = r["items"][:5]
        np5.append(sum(relevant(x, r["expected"]) for x in top) / max(1, min(5, total)))
        hit1.append(1.0 if top and relevant(top[0], r["expected"]) else 0.0)
        asked += 1 if r.get("asked") else 0
    n = len(rows)
    return {"queries": n, "nP@5": round(sum(np5) / n, 3), "Hit@1": round(sum(hit1) / n, 3), "clarification_rate": round(asked / n, 3)}
