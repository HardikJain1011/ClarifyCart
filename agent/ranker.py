"""Stage 4b: preference-aware re-ranking. Hard constraints filter; predicted preferences are weighted by confidence."""

def rerank(cands, slots, preds):
    out = []
    mp = preds["max_price"]["value"] if preds["max_price"] else None
    for item, base in cands:
        s = 0.4 * base
        s += sum(p["conf"] for p in preds["tags"] if p["tag"] in item["tags"])
        if slots["brand"] and item["brand"] == slots["brand"]: s += 0.5
        s += 0.3 * item["rating"] / 5
        if mp: s += 0.1 * item["price"] / mp   # mild preference for using the budget well
        out.append((s, item))
    out.sort(key=lambda t: -t[0])
    return [i for _, i in out]
