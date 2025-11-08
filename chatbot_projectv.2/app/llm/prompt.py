# app/llm/prompt.py
# Purpose: Strict prompts tailored to legislative and regulatory Q&A.

def build_prompt(query: str, lang: str, context_chunks: list) -> str:
    """
    Compose a constrained prompt: answer only from provided context.
    """
    role = "Сарапшы" if lang == "kz" else "Эксперт"
    header_kz = (
        f"{role} ретінде жауап беріңіз.\n"
        "Тек контекстке сүйеніңіз, ойдан шығармаңыз.\n"
        "Қажет болса, бап/тармақ атауларын келтіріңіз.\n"
    )
    header_ru = (
        f"Как {role} отвечайте строго по контексту.\n"
        "Не придумывайте, указывайте статьи/пункты при необходимости.\n"
    )
    header = header_kz if lang == "kz" else header_ru

    ctx = ""
    for i, chunk in enumerate(context_chunks):
        # Limit chunk size to prevent prompt overflow
        snippet = chunk.page_content[:3800]
        src = chunk.metadata.get("source", "")
        ctx += f"\n[Контекст {i}] Источник: {src}\n{snippet}\n"

    q_header = "Сұрақ:" if lang == "kz" else "Вопрос:"
    instr_kz = "Жауапты қысқа әрі нақты беріңіз. Егер анық ереже жоқ болса, соны айтыңыз."
    instr_ru = "Дайте краткий и точный ответ. Если нормы нет в контексте — скажите об этом."
    instr = instr_kz if lang == "kz" else instr_ru

    prompt = f"{header}\n{ctx}\n{q_header} {query}\n{instr}"
    return prompt