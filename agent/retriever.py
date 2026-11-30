"""Stage 4a: hybrid retrieval = BM25 (lexical) + character n-gram TF-IDF cosine (fuzzy/semantic stand-in). Pure stdlib."""
import math, re
from collections import Counter

def toks(s):
    return re.findall(r"[a-z0-9]+", s.lower().replace("-", " "))

def doc_text(x):
    return f"{x['name']} {x['category']} {x['brand']} {' '.join(x['tags'])}"

def ngrams(s, n=3):
    s = " " + " ".join(toks(s)) + " "
    return [s[i:i + n] for i in range(max(len(s) - n + 1, 1))]

class HybridIndex:
    def __init__(self, catalog, k1=1.5, b=0.75):
        self.items, self.k1, self.b = catalog, k1, b
        self.docs = [toks(doc_text(x)) for x in catalog]
        self.avg = sum(map(len, self.docs)) / len(self.docs)
        df = Counter(t for d in self.docs for t in set(d))
        N = len(self.docs)
        self.idf = {t: math.log(1 + (N - c + .5) / (c + .5)) for t, c in df.items()}
        self.tf = [Counter(d) for d in self.docs]
        grams = [Counter(ngrams(doc_text(x))) for x in catalog]
        gdf = Counter(g for c in grams for g in c)
        self.gidf = {g: math.log(1 + N / c) for g, c in gdf.items()}
        self.gvec = [self._norm({g: v * self.gidf[g] for g, v in c.items()}) for c in grams]

    @staticmethod
    def _norm(v):
        n = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {k: x / n for k, x in v.items()}

    def bm25(self, i, qt):
        d, tf, s = len(self.docs[i]), self.tf[i], 0.0
        for t in qt:
            if t in tf:
                s += self.idf[t] * tf[t] * (self.k1 + 1) / (tf[t] + self.k1 * (1 - self.b + self.b * d / self.avg))
        return s

    def search(self, query, ids=None, k=50):
        ids = list(range(len(self.items))) if ids is None else ids
        if not ids: return []
        qt = toks(query)
        qv = self._norm({g: v * self.gidf.get(g, 0) for g, v in Counter(ngrams(query)).items()})
        lex = [self.bm25(i, qt) for i in ids]
        sem = [sum(w * self.gvec[i].get(g, 0) for g, w in qv.items()) for i in ids]
        def mm(a):
            lo, hi = min(a), max(a)
            return [(x - lo) / (hi - lo) if hi > lo else 0.0 for x in a]
        lex, sem = mm(lex), mm(sem)
        scored = sorted(((0.6 * l + 0.4 * s, i) for l, s, i in zip(lex, sem, ids)), reverse=True)[:k]
        return [(self.items[i], sc) for sc, i in scored]

    def bm25_only(self, query, k=5):
        qt = toks(query)
        sc = sorted(((self.bm25(i, qt), i) for i in range(len(self.items))), reverse=True)[:k]
        return [self.items[i] for _, i in sc]
