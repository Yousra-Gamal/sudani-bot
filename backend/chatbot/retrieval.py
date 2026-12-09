"""Hybrid retrieval: FAISS semantic search + BM25, merged with Reciprocal Rank Fusion, then reranked."""
import collections

import faiss
import numpy as np
from rank_bm25 import BM25Okapi

from .config import CONTEXT_DOCS
from .knowledge_base import KB, REC
from .retrieval_models import embed, rerank
from .text_utils import norm_ar, tokenize, unit_ok


IDX = {}   # company -> (ids, faiss index, bm25)
for comp, g in KB.groupby("company"):
    ids = g["id"].tolist()
    vecs = embed(g["index_text"].tolist())
    index = faiss.IndexFlatIP(vecs.shape[1]); index.add(vecs)
    IDX[comp] = (ids, index, BM25Okapi([tokenize(t) for t in g["index_text"]]))
print("شركات في قاعدة المعرفة:", list(IDX))

def _hit(i, score):
    r = REC[i]
    return {"id": i, "score": float(score), "title": r["title"], "text": r["text"], "category": r["category"],
            "company": r["company"], "source": r["source"]}

def retrieve(query, company, k_each=20, k_rerank=12):
    if company not in IDX:
        return []
    ids, index, bm25 = IDX[company]
    _, I = index.search(embed([query]), min(k_each, len(ids)))
    rrf = collections.defaultdict(float)
    for r, i in enumerate(I[0]):
        if i >= 0:
            rrf[ids[i]] += 1 / (60 + r)
    bm = bm25.get_scores(tokenize(query))
    for r, i in enumerate(np.argsort(-bm)[:k_each]):
        if bm[i] > 0:
            rrf[ids[i]] += 1 / (60 + r)
    cand = sorted(rrf, key=rrf.get, reverse=True)[:k_rerank]
    if not cand:
        return []
    scores = rerank(query, [REC[c]["index_text"] for c in cand])
    return sorted([_hit(c, s) for c, s in zip(cand, scores)], key=lambda h: -h["score"])

def select_context(hits, query=None):
    if query is not None:
        hits = [h for h in hits if unit_ok(query, h["text"])]

        q = norm_ar(query)
        is_branch_query = any(
            word in q for word in ["فرع", "فروع", "مركز", "مراكز"]
        )

        if is_branch_query:
            doc_text = lambda h: norm_ar(h["title"] + " " + h["text"])

            if "بحري" in q:
                hits = [h for h in hits if "بحري" in doc_text(h)]

            elif "ام درمان" in q:
                hits = [h for h in hits if "ام درمان" in doc_text(h)]

            elif "الخرطوم" in q:
                hits = [h for h in hits if "الخرطوم" in doc_text(h)]

    if not hits:
        return []

    top = max(h["score"] for h in hits)
    threshold = 0.5 * top

    return [
        h for h in hits
        if h["score"] >= threshold
    ][:CONTEXT_DOCS]

def contact_context(company):
    # طرق التواصل مع موظف بتتجاب من قاعدة المعرفة نفسها (الفئة: خدمة العملاء)، فما في أرقام في الكود
    return [dict(_hit(i, 1.0)) for i, r in REC.items() if r["company"] == company and r["category"] == "خدمة العملاء"][:2]
