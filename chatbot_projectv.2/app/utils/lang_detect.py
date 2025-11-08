# app/utils/lang_detect.py
# Purpose: Detect if a user query is Kazakh or Russian (fallback to Russian).

import re

KZ_CHARS = set("әіңғүұқөhӘІҢҒҮҰҚӨH")  # Kazakh-specific letters
RU_CYRILLIC = re.compile(r"[А-Яа-яЁё]")

def detect_lang(text: str) -> str:
    """
    Returns 'kz' or 'ru'. If mixed, choose the dominant script.
    Fallback: 'ru' to align with broader availability.
    """
    if not text or not isinstance(text, str):
        return "ru"
    kz_hits = sum(1 for ch in text if ch in KZ_CHARS)
    ru_hits = len(RU_CYRILLIC.findall(text))
    if kz_hits > ru_hits:
        return "kz"
    elif ru_hits > kz_hits:
        return "ru"
    # If equal or none, heuristic: choose 'kz' for presence of typical Kazakh words
    if any(w in text.lower() for w in ["сұрыптау", "сақтау", "қазақстан", "уақытша", "арнайы", "неліктен", "қай", "қашан", "әдістеме", "заңнама", "тұрақты", "мемлекеттік", "қағида", "ереже", "заң", "қандай", "құжат"]):
        return "kz"
    return "ru"