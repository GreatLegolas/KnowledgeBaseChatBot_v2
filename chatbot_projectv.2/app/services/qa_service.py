# app/services/qa_service.py
# Purpose: Pipeline: detect language → retrieve docs → compose prompt → query LLM.

from typing import Dict
from app.services.language_router import route_language
from app.retriever.retrieval import retrieve
from app.llm.llm_client import get_llm, SimpleLLMScorer
from app.llm.prompt import build_prompt
from app.llm.summarizer import compress_chunks
from app.utils.logging import logger
from app.config import ENABLE_LLM_RERANK
from app.config import QA_HISTORY_PATH
import json
import time
import os

def answer_question(question: str) -> Dict:
    lang = route_language(question)
    logger.info(f"[Q&A] Detected language: {lang}")

    llm_main = get_llm()
    llm_scorer = SimpleLLMScorer() if ENABLE_LLM_RERANK else None

    # Retrieve documents
    docs = retrieve(question, lang, llm=llm_scorer)

    # If total context exceeds safe window, compress
    total_chars = sum(len(d.page_content) for d in docs)
    if total_chars > 12000:
        summary = compress_chunks([d.page_content for d in docs], llm=llm_scorer, target_chars=6000)
        # Build prompt with summarized brief as a single context
        prompt = build_prompt(question, lang, [])
        prompt = prompt + ("\n\nСводка контекста:\n" if lang == "ru" else "\n\nКонтексттің қысқаша мазмұны:\n") + summary
    else:
        prompt = build_prompt(question, lang, docs)

    # Query LLM
    resp = llm_main.invoke(prompt)
    content = getattr(resp, "content", str(resp))

    # Persist Q/A for learning
    try:
        os.makedirs(os.path.dirname(QA_HISTORY_PATH), exist_ok=True)
        with open(QA_HISTORY_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "ts": int(time.time()),
                "lang": lang,
                "question": question,
                "docs": [{"source": d.metadata.get("source", ""), "start": d.metadata.get("chunk_start", 0)} for d in docs],
                "answer": content
            }, ensure_ascii=False) + "\n")
    except Exception as e:
        logger.error(f"[Q&A] Failed to write history: {e}")

    return {"lang": lang, "answer": content}