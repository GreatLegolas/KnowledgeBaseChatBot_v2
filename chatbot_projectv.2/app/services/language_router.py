# app/services/language_router.py
# Purpose: Determine language and select the correct index.

from app.utils.lang_detect import detect_lang

def route_language(question: str) -> str:
    return detect_lang(question)