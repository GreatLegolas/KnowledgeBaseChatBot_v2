# app/routers/admin.py
# Purpose: Admin utilities for health checks, manual reindex, feedback submission.

from fastapi import APIRouter, Query
from app.indexing.indexer import build_or_update
from app.services.feedback_service import submit_feedback, suggest_weight_adjustment
from app.utils.logging import logger

router = APIRouter()

@router.get("/health")
def health():
    return {"status": "ok"}

@router.post("/reindex")
def reindex(lang: str = Query(..., regex="^(kz|ru)$")):
    build_or_update(lang)
    return {"ok": True, "lang": lang}

@router.post("/feedback")
def feedback(question: str, answer: str, lang: str = Query(..., regex="^(kz|ru)$"), rating: int = 0, comment: str = ""):
    ok = submit_feedback(question, answer, lang, rating, comment)
    weight = suggest_weight_adjustment()
    logger.info(f"[ADMIN] Suggested fusion weight: {weight}")
    return {"ok": ok, "suggested_fusion_weight": weight}