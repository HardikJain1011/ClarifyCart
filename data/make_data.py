"""Builds a synthetic INR catalog + dev set (used because the official dev set must be dropped in separately).
Run:  python data/make_data.py"""
import json, math, os, random, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from agent.data import percentile
from agent.predictor import PCT

random.seed(7)
SPEC = {
 "shoes": dict(brands=["Nike", "Adidas", "Puma", "Asics", "Skechers"], models=["Running Shoes", "Trail Shoes", "Casual Sneakers"],
               tags=["waterproof", "lightweight", "cushioned", "breathable"], price=(1500, 15000)),
 "jacket": dict(brands=["Columbia", "Decathlon", "Wildcraft", "North Face"], models=["Rain Jacket", "Puffer Jacket", "Windcheater"],
                tags=["waterproof", "lightweight", "insulated", "packable"], price=(1200, 18000)),
 "headphones": dict(brands=["Sony", "boAt", "JBL", "Bose", "Sennheiser"], models=["Wireless Headphones", "Earbuds", "Over-Ear Headset"],
                    tags=["wireless", "noise-cancelling", "bass", "sweatproof", "long-battery"], price=(800, 30000)),
 "laptop": dict(brands=["Dell", "HP", "Lenovo", "Asus", "Apple"], models=["Ultrabook", "Gaming Laptop", "Notebook"],
                tags=["gaming", "lightweight", "long-battery", "high-ram", "ultrabook"], price=(30000, 180000)),
 "backpack": dict(brands=["Wildcraft", "Skybags", "Decathlon", "American Tourister", "Samsonite"], models=["Backpack", "Travel Backpack", "Daypack"],
                  tags=["waterproof", "laptop-compartment", "lightweight", "travel", "anti-theft"], price=(600, 8000)),
 "smartwatch": dict(brands=["Apple", "Samsung", "Noise", "Fire-Boltt", "Garmin"], models=["Smartwatch", "Fitness Watch", "Sport Watch"],
                    tags=["waterproof", "gps", "long-battery", "fitness", "amoled"], price=(1500, 60000)),
}
PH = {  # explicit tag -> everyday "use" phrase that should imply it
 "shoes": ({"waterproof": "rainy weather", "lightweight": "running"}, ["shoes", "sneakers"]),
 "jacket": ({"waterproof": "monsoon", "insulated": "winter"}, ["jacket"]),
 "headphones": ({"noise-cancelling": "long flights", "sweatproof": "gym workouts"}, ["headphones", "earphones"]),
 "laptop": ({"gaming": "gaming", "high-ram": "coding"}, ["laptop"]),
 "backpack": ({"waterproof": "trekking", "laptop-compartment": "college"}, ["backpack"]),
 "smartwatch": ({"fitness": "gym", "long-battery": "office"}, ["smartwatch"]),
}

def build_catalog(per_cat=16):
    cat = []
    for c, s in SPEC.items():
        lo, hi = s["price"]
        for i in range(per_cat):
            brand = random.choice(s["brands"])
            price = int(round(math.exp(random.uniform(math.log(lo), math.log(hi))) / 10) * 10)
            cat.append({"id": f"{c[:3].upper()}-{i:03d}", "name": f"{brand} {random.choice(s['models'])} {random.randint(10, 99)}",
                        "category": c, "brand": brand, "price": price, "rating": round(random.uniform(3.5, 4.8), 1),
                        "tags": sorted(random.sample(s["tags"], random.choice([1, 2, 3])))})
    return cat

def nice_up(x):
    step = 500 if x < 10000 else 1000 if x < 100000 else 5000
    return int(math.ceil(x / step) * step)

def fmt_budget(b):
    r = random.random()
    if b % 1000 == 0 and r < .4: return f"under {b // 1000}k"
    if r < .7: return f"under ₹{b}"
    return f"below {b}"

def pick_budget(items):
    ps = sorted(x["price"] for x in items)
    return nice_up(ps[min(random.randint(2, 4), len(ps) - 1)])

def rel(items, exp):
    return [x for x in items if x["category"] == exp["category"] and x["price"] <= exp["max_price"]
            and all(t in x["tags"] for t in exp.get("required_tags", [])) and (not exp.get("brand") or x["brand"] == exp["brand"])]

def build_dev(cat):
    dev, n = [], 0
    def add(kind, query, exp, reply=None):
        nonlocal n
        n += 1
        dev.append({"id": f"Q{n:03d}", "type": kind, "query": query, "reply": reply, "expected": exp})
    for c in SPEC:
        items = [x for x in cat if x["category"] == c]
        tags, words = PH[c]
        tl = list(tags)
        for t in tl:                                   # 1) fully specified
            m = [x for x in items if t in x["tags"]]
            if len(m) < 3: continue
            b = pick_budget(m)
            add("full", f"{t.replace('-', ' ')} {random.choice(words)} {fmt_budget(b)}", {"category": c, "max_price": b, "required_tags": [t]})
        for t in tl:                                   # 2) vague: use-case + fuzzy budget
            mp = int(percentile([x["price"] for x in items], PCT["moderate"]))
            e = {"category": c, "max_price": mp, "required_tags": [t]}
            if len(rel(items, e)) >= 2:
                add("vague", f"{random.choice(words)} for {tags[t]}, not too expensive", e)
        t = tl[0]                                      # 3) missing budget -> must ask
        m = [x for x in items if t in x["tags"]]
        if len(m) >= 3:
            b = pick_budget(m)
            add("needs_budget", f"{t.replace('-', ' ')} {random.choice(words)}", {"category": c, "max_price": b, "required_tags": [t]}, reply=fmt_budget(b))
        br = random.choice(sorted({x["brand"] for x in items}))   # 4) brand + budget
        mb = [x for x in items if x["brand"] == br]
        if len(mb) >= 2:
            b = pick_budget(mb) if len(mb) > 2 else nice_up(max(x["price"] for x in mb))
            add("brand", f"{br} {random.choice(words)} {fmt_budget(b)}", {"category": c, "max_price": b, "brand": br})
        b = pick_budget(items)                         # 5) missing category -> must ask
        add("needs_category", f"I need a gift for my {random.choice(['brother', 'sister', 'friend', 'dad'])}",
            {"category": c, "max_price": b, "required_tags": []}, reply=f"{random.choice(words)} {fmt_budget(b)}")
    return dev

if __name__ == "__main__":
    cat = build_catalog()
    dev = build_dev(cat)
    for q in dev:
        assert len(rel(cat, q["expected"])) >= 2, q
    json.dump(cat, open(os.path.join(ROOT, "data", "catalog.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    json.dump(dev, open(os.path.join(ROOT, "data", "dev_set.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(len(cat), "products,", len(dev), "dev queries")
