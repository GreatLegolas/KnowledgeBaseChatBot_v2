# app/services/feedback_service.py
# Purpose: Store user feedback, provide hooks to tune fusion weights.

import os
import json
import time
from app.config import FEEDBACK_PATH
from app.utils.logging import logger

def submit_feedback(question: str, answer: str, lang: str, rating: int, comment: str = "") -> bool:
    """
    rating: +1 (good) or -1 (bad). 0 neutral. Comment optional.
    """
    try:
        os.makedirs(os.path.dirname(FEEDBACK_PATH), exist_ok=True)
        with open(FEEDBACK_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "ts": int(time.time()),
                "lang": lang,
                "question": question,
                "answer": answer,
                "rating": rating,
                "comment": comment
            }, ensure_ascii=False) + "\n")
        logger.info("[FEEDBACK] Recorded feedback.")
        return True
    except Exception as e:
        logger.error(f"[FEEDBACK] Failed to record: {e}")
        return False

def suggest_weight_adjustment() -> float:
    """
    Naive suggestion: if recent bad feedback > good, tilt weight toward BM25 (lexical).
    """
    good = 0
    bad = 0
    try:
        with open(FEEDBACK_PATH, "r", encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                r = int(rec.get("rating", 0))
                if r > 0: good += 1
                elif r < 0: bad += 1
    except Exception:
        pass
    if bad > good:
        return 0.4  # more BM25 weight
    return 0.5