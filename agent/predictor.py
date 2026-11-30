"""Stage 2: fill the gaps. Every guess carries a confidence and a human-readable reason."""
from .data import category_prices, tag_vocab, percentile

PCT = {"cheap": 0.33, "moderate": 0.60}   # price percentile within category for vague budget words

def predict(slots, catalog, ctx=None):
    ctx = ctx or {}
    cat = slots["category"]
    prices = category_prices(catalog, cat) if cat else []
    preds = {"max_price": None, "tags": []}

    if slots["max_price"]:
        preds["max_price"] = {"value": slots["max_price"], "conf": 1.0, "why": "you stated this budget"}
    elif slots["price_desc"] and prices:
        v = int(percentile(prices, PCT[slots["price_desc"]]))
        preds["max_price"] = {"value": v, "conf": 0.7,
                              "why": f"'{slots['price_desc']}' ≈ the {int(PCT[slots['price_desc']]*100)}th percentile for {cat}"}
    elif ctx.get("budget_style") == "budget" and prices:
        v = int(percentile(prices, PCT["moderate"]))
        preds["max_price"] = {"value": v, "conf": 0.6, "why": "your profile prefers lower prices"}

    vocab = set(tag_vocab(catalog, cat)) if cat else None
    for word, tags in slots["use_hits"]:
        for t in tags:
            if vocab is None or t in vocab:
                preds["tags"].append({"tag": t, "conf": 0.7, "why": f"'{word}' usually calls for {t.replace('-', ' ')}"})
    return preds
