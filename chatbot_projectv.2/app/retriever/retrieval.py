# app/retriever/retrieval.py
# Purpose: Combine FAISS and BM25, fuse ranks, LLM-rerank, and return final top-k.

from typing import List
from app.config import (
    INDEX_KZ_DIR, INDEX_RU_DIR, OPENAI_API_KEY, TOP_K_SIM, TOP_K_BM25,
    TOP_K_FUSED, TOP_K_FINAL, RECIPROCAL_RANK_WEIGHT, ENABLE_LLM_RERANK, ENABLE_IN_MEMORY_CACHE
)
from app.indexing.faiss_store import load_faiss, to_langchain_docs
from app.indexing.indexer import ensure_index_loaded
from app.utils.cache import cache
from app.utils.logging import logger
from app.retriever.hybrid_bm25 import build_bm25, bm25_top_k
from app.retriever.reranker import reciprocal_rank_fusion, llm_score_documents
from langchain.docstore.document import Document

def get_index_dir(lang: str) -> str:
    return INDEX_KZ_DIR if lang == "kz" else INDEX_RU_DIR

def retrieve(query: str, lang: str, llm=None) -> List[Document]:
    index_dir = get_index_dir(lang)

    # Load or build index, cache vectorstore and BM25
    vs = cache.get(f"faiss_{lang}") if ENABLE_IN_MEMORY_CACHE else None
    if not vs:
        vs = ensure_index_loaded(lang)
        if ENABLE_IN_MEMORY_CACHE:
            cache.set(f"faiss_{lang}", vs)

    all_docs_langchain = cache.get(f"docs_{lang}")
    bm25 = cache.get(f"bm25_{lang}")

    if not all_docs_langchain or not bm25:
        # Need to reconstruct LangChain Documents from FAISS store
        # FAISS store internally has docstore; extract documents
        # Note: FAISS does not expose docs directly; we rebuild from persisted metadata/texts via similarity search on a dummy query.
        try:
            # Approximate: sample top 200 docs to build BM25
            sample_docs = vs.similarity_search("вашеключевоеслово", k=200) + vs.similarity_search("сіздіңкілтсөз", k=200)
            if not sample_docs:
                sample_docs = vs.similarity_search("document", k=50)
            all_docs_langchain = sample_docs
        except Exception:
            all_docs_langchain = []

        bm25 = build_bm25(all_docs_langchain)
        if ENABLE_IN_MEMORY_CACHE:
            cache.set(f"docs_{lang}", all_docs_langchain)
            cache.set(f"bm25_{lang}", bm25)

    # FAISS similarity top-k
    faiss_docs = vs.similarity_search(query, k=TOP_K_SIM)

    # BM25 lexical top-k
    bm25_docs = bm25_top_k(bm25, query, top_k=TOP_K_BM25)

    # Fuse ranks
    fused = reciprocal_rank_fusion(faiss_docs, bm25_docs, weight=RECIPROCAL_RANK_WEIGHT)
    fused = fused[:TOP_K_FUSED]

    # Optional LLM rerank
    if ENABLE_LLM_RERANK and llm:
        scored = llm_score_documents(llm, query, fused)
        fused = [d for d, _ in scored]

    final_docs = fused[:TOP_K_FINAL]
    logger.debug(f"[RETRIEVE] lang={lang} faiss={len(faiss_docs)} bm25={len(bm25_docs)} fused={len(fused)} final={len(final_docs)}")
    return final_docs