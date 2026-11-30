"""Stage 3: clarify-or-act. Ask at most ONE question, only if the answer would change the results."""
from .data import category_prices, percentile

def next_question(slots, preds, catalog):
    if not slots["category"]:
        return ("category", "What kind of product are you looking for (e.g. shoes, laptop, headphones, backpack)?")
    if preds["max_price"] is None and not slots["premium"]:
        prices = category_prices(catalog, slots["category"])
        lo, hi = percentile(prices, 0.1), percentile(prices, 0.9)
        if hi / max(lo, 1) > 3:   # wide price spread -> budget matters a lot
            return ("budget", f"What's your budget? {slots['category'].title()} here range from about ₹{int(lo):,} to ₹{int(hi):,}.")
    return None
