# app/retriever/reranker.py
# Purpose: Reciprocal rank fusion + optional LLM scoring for final rerank.

from typing import List, Tuple
from langchain.docstore.document import Document

def reciprocal_rank_fusion(list_a: List[Document], list_b: List[Document], weight: float = 0.5, k: int = 60) -> List[Document]:
    """
    Simple RRF: score(d) = sum(1 / (k + rank))
    weight can bias FAISS vs BM25 by altering ranks before combining (here shown as passthrough).
    """
    def score_list(docs: List[Document]):
        scores = {}
        for r, d in enumerate(docs, start=1):
            key = d.page_content[:80] + str(d.metadata.get("source", ""))
            scores[key] = scores.get(key, 0.0) + 1.0 / (k + r)
        return scores

    scores_a = score_list(list_a)
    scores_b = score_list(list_b)

    combined = {}
    keys = set(list(scores_a.keys()) + list(scores_b.keys()))
    for key in keys:
        combined[key] = (scores_a.get(key, 0.0) * weight) + (scores_b.get(key, 0.0) * (1.0 - weight))

    # Reconstruct docs by key order
    # Keep the first matching doc instance from list_a then list_b
    ordered = sorted(keys, key=lambda k: combined[k], reverse=True)
    out_docs = []
    seen = set()
    def find_doc(key, lists):
        for lst in lists:
            for d in lst:
                if (d.page_content[:80] + str(d.metadata.get("source", ""))) == key:
                    return d
        return None

    for key in ordered:
        if key in seen:
            continue
        doc = find_doc(key, [list_a, list_b])
        if doc:
            out_docs.append(doc)
            seen.add(key)
    return out_docs

def llm_score_documents(llm, query: str, docs: List[Document]) -> List[Tuple[Document, float]]:
    """
    Ask LLM to assign a relevance score (0-1) to each doc for the query.
    Lightweight cross-encoder approximation with minimal token usage.
    """
    prompt = (
        "You are ranking legal context passages for relevance.\n"
        f"Query: {query}\n"
        "For each passage, return a relevance score between 0 and 1.\n"
        "Output format: index: score\n"
    )
    for i, d in enumerate(docs):
        prompt += f"\nPassage {i}:\n{d.page_content[:1200]}\n"

    try:
        resp = llm.predict(prompt)  # using a simple completion style
        # naive parse: look for lines "index: score"
        scored = []
        lines = [l.strip() for l in resp.splitlines() if l.strip()]
        mapping = {}
        for line in lines:
            if ":" in line:
                idx_str, score_str = line.split(":", 1)
                idx_str = idx_str.strip().lower().replace("passage", "").strip()
                try:
                    idx = int(idx_str)
                    score = float(score_str.strip())
                    mapping[idx] = score
                except Exception:
                    continue
        for i, d in enumerate(docs):
            scored.append((d, mapping.get(i, 0.5)))
        # sort descending by score
        return sorted(scored, key=lambda x: x[1], reverse=True)
    except Exception:
        # fallback: equal scores
        return [(d, 0.5) for d in docs]