"""Orchestrator: parse -> predict -> clarify-or-act -> retrieve -> rerank -> explain."""
from .data import load_catalog
from .parser import parse
from .predictor import predict
from .policy import next_question
from .retriever import HybridIndex
from .ranker import rerank
from .explainer import explain, assumptions

_cache = {}
def _get():
    if "c" not in _cache:
        c = load_catalog(); _cache["c"] = (c, HybridIndex(c))
    return _cache["c"]

def handle(query, ctx=None, allow_clarify=True, catalog=None, index=None, k=5):
    cat, idx = (catalog, index) if catalog is not None and index is not None else _get()
    slots = parse(query, cat)
    preds = predict(slots, cat, ctx)
    if allow_clarify:
        q = next_question(slots, preds, cat)
        if q:
            return {"type": "clarify", "slot": q[0], "question": q[1], "slots": slots, "preds": preds}
    if not slots["category"]:
        return {"type": "results", "items": [], "slots": slots, "preds": preds,
                "assumptions": ["Could not determine a product category"]}

    mp = preds["max_price"]["value"] if preds["max_price"] else None
    def ok(x, hard_tags=True, slack=1.0):
        if x["category"] != slots["category"]: return False
        if mp and x["price"] > mp * slack: return False
        if hard_tags and any(t not in x["tags"] for t in slots["explicit_tags"]): return False
        return True
    ids = [i for i, x in enumerate(idx.items) if ok(x)]
    if len(ids) < 3:                       # relax: explicit tags become soft, budget +15%
        ids = [i for i, x in enumerate(idx.items) if ok(x, False, 1.15)]
    qtext = " ".join([slots["category"], *slots["explicit_tags"], slots["raw"]])
    cands = idx.search(qtext, ids, k=50)
    top = rerank(cands, slots, preds)[:k]
    return {"type": "results", "slots": slots, "preds": preds, "assumptions": assumptions(slots, preds),
            "items": [dict(x, why=explain(x, slots, preds)) for x in top]}
