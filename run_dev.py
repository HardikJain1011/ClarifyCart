"""Runs 3 systems on the dev set and writes outputs/.
   python run_dev.py [--dev data/dev_set.json] [--catalog data/catalog.json]
To use the official dev set, convert it to the same JSON shape (see README) or edit load_dev()."""
import argparse, csv, json, os
from agent.core import handle
from agent.data import load_catalog
from agent.retriever import HybridIndex
from eval.metrics import score

ap = argparse.ArgumentParser()
ap.add_argument("--dev", default="data/dev_set.json")
ap.add_argument("--catalog", default=None)
a = ap.parse_args()

catalog = load_catalog(a.catalog)
index = HybridIndex(catalog)
dev = json.load(open(a.dev, encoding="utf-8"))
os.makedirs("outputs", exist_ok=True)

def baseline(q):
    return {"items": index.bm25_only(q["query"], 5), "asked": False}

def no_clarify(q):
    r = handle(q["query"], allow_clarify=False, catalog=catalog, index=index)
    return {"items": r["items"], "asked": False}

def full(q):
    r = handle(q["query"], catalog=catalog, index=index)
    asked = r["type"] == "clarify"
    if asked:   # simulate the shopper answering the single question
        r = handle(q["query"] + ". " + (q.get("reply") or ""), allow_clarify=False, catalog=catalog, index=index)
    return {"items": r["items"], "asked": asked, "assumptions": r.get("assumptions", [])}

systems = {"baseline_bm25": baseline, "clarifycart_no_clarify": no_clarify, "clarifycart_full": full}
summary, detail = {}, []
for name, fn in systems.items():
    rows = []
    for q in dev:
        o = fn(q)
        rows.append({"expected": q["expected"], **o})
        detail.append({"system": name, "id": q["id"], "type": q["type"], "query": q["query"], "asked_question": o["asked"],
                       "top5": [x["id"] for x in o["items"][:5]], "top1_name": o["items"][0]["name"] if o["items"] else ""})
    summary[name] = score(rows, catalog)
    by_type = {}
    for q, r in zip(dev, rows):
        by_type.setdefault(q["type"], []).append(r)
    summary[name]["by_type_Hit@1"] = {t: score(rs, catalog)["Hit@1"] for t, rs in by_type.items()}

json.dump(summary, open("outputs/metrics.json", "w"), indent=2)
with open("outputs/dev_predictions.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(detail[0])); w.writeheader()
    for d in detail:
        d["top5"] = " ".join(d["top5"]); w.writerow(d)

lines = ["| System | nP@5 | Hit@1 | Clarification rate |", "|---|---|---|---|"]
for n, s in summary.items():
    lines.append(f"| {n} | {s['nP@5']} | {s['Hit@1']} | {s['clarification_rate']} |")
open("outputs/metrics.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines)); print(json.dumps({n: s["by_type_Hit@1"] for n, s in summary.items()}, indent=1))
