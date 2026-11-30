"""Stage 1: intent + slot extraction (rule-based, no API needed; swap in an LLM if you like)."""
import re

CATEGORY_SYN = {
    "shoes": ["shoes", "shoe", "sneakers", "sneaker", "trainers", "footwear"],
    "jacket": ["jacket", "raincoat", "windcheater", "coat"],
    "headphones": ["headphones", "headphone", "earphones", "earbuds", "headset"],
    "laptop": ["laptop", "notebook"],
    "backpack": ["backpack", "rucksack", "bag"],
    "smartwatch": ["smartwatch", "smart watch", "fitness band", "watch"],
}
# everyday use-case -> tags it usually implies (soft preferences, confidence < 1)
USE_CASES = [
    (r"\brain\w*|\bmonsoon\w*|\bswim\w*|\btrek\w*|\bhik\w*", ["waterproof"]),
    (r"\brunn\w*|\bjogg\w*|\brun\b", ["lightweight"]),
    (r"\bgym\w*|\bworkout\w*", ["sweatproof", "fitness"]),
    (r"\bflight\w*|\bnoisy\b", ["noise-cancelling"]),
    (r"\bwinter\w*|\bcold\b|\bsnow\w*", ["insulated"]),
    (r"\bgaming\b|\bgames?\b", ["gaming"]),
    (r"\bcoding\b|\bprogramming\b|\bdevelop\w*", ["high-ram"]),
    (r"\boffice\b|\bwork\b", ["long-battery"]),
    (r"\bcollege\b|\bstudent\w*", ["laptop-compartment"]),
    (r"\btravel\w*|\btrip\b", ["travel"]),
]
EXTRA_TAG_WORDS = {"waterproof": ["water proof", "water-resistant", "water resistant"],
                   "noise-cancelling": ["noise cancelling", "noise canceling", "anc"],
                   "long-battery": ["long battery", "battery life"],
                   "high-ram": ["high ram"]}
CHEAP = ["cheap", "inexpensive", "low budget", "budget friendly", "budget-friendly", "tight budget"]
MODERATE = ["not too expensive", "not too costly", "affordable", "reasonable", "mid-range", "midrange", "value for money"]
PREMIUM = ["premium", "high-end", "high end", "flagship"]

PRICE_RE = re.compile(
    r"(?:under|below|less than|within|upto|up to|max(?:imum)?|around|budget(?: is| of)?)\s*(?:rs\.?|₹|inr)?\s*([\d,]+(?:\.\d+)?)\s*(k|lakhs?|l)?\b", re.I)
PRICE_RE2 = re.compile(r"(?:rs\.?|₹|inr)\s*([\d,]+(?:\.\d+)?)\s*(k|lakhs?|l)?\b", re.I)

def _num(m):
    v = float(m.group(1).replace(",", ""))
    suf = (m.group(2) or "").lower()
    if suf == "k": v *= 1000
    elif suf.startswith("l"): v *= 100000
    return int(v)

def parse(query, catalog):
    q = " " + query.lower() + " "
    vocab = sorted({t for x in catalog for t in x["tags"]})
    brands = sorted({x["brand"] for x in catalog}, key=len, reverse=True)

    # explicit tags (and strip their phrases so "laptop compartment" doesn't look like a laptop)
    explicit, stripped = [], q
    for t in vocab:
        for phrase in [t.replace("-", " "), t] + EXTRA_TAG_WORDS.get(t, []):
            if re.search(r"\b" + re.escape(phrase) + r"\b", stripped):
                explicit.append(t)
                stripped = re.sub(r"\b" + re.escape(phrase) + r"\b", " ", stripped)
                break

    category, best = None, 10**9
    for cat, syns in CATEGORY_SYN.items():
        for s in syns:
            m = re.search(r"\b" + re.escape(s) + r"\b", stripped)
            if m and m.start() < best:
                category, best = cat, m.start()

    max_price = None
    m = PRICE_RE.search(q) or PRICE_RE2.search(q)
    if m: max_price = _num(m)

    desc = None
    if any(w in q for w in CHEAP): desc = "cheap"
    elif any(w in q for w in MODERATE): desc = "moderate"

    brand = next((b for b in brands if re.search(r"\b" + re.escape(b.lower()) + r"\b", q)), None)

    use_hits = []
    for pat, tags in USE_CASES:
        m = re.search(pat, stripped)
        if m: use_hits.append((m.group(0), [t for t in tags if t not in explicit]))
    return {"category": category, "max_price": max_price, "price_desc": desc,
            "premium": any(w in q for w in PREMIUM), "brand": brand,
            "explicit_tags": explicit, "use_hits": use_hits, "raw": query}
