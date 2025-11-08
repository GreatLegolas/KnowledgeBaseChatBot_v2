# app/llm/summarizer.py
# Purpose: Summarize long retrieved chunks to fit context windows when needed.

from typing import List
from langchain_openai import ChatOpenAI
from app.config import OPENAI_API_KEY, LLM_MODEL_SUMMARIZER
from app.utils.logging import logger
import tiktoken

def compress_chunks(chunks, llm, target_chars=6000, max_total_tokens=8192):
    """
    Summarize a list of text chunks into a single compact brief.
    """
    enc = tiktoken.encoding_for_model("gpt-4")
    prompt = "Сожми и переформулируй следующее содержимое:\n\n" + "\n\n".join(chunks)

    input_tokens = len(enc.encode(prompt))
    max_completion_tokens = max_total_tokens - input_tokens

    if max_completion_tokens <= 0:
        # Truncate input to fit
        while input_tokens > max_total_tokens - 1000 and chunks:
            chunks.pop()
            prompt = "Сожми и переформулируй следующее содержимое:\n\n" + "\n\n".join(chunks)
            input_tokens = len(enc.encode(prompt))
        max_completion_tokens = 1000

    try:
        response = llm.invoke(prompt, model_kwargs={"max_completion_tokens": max_completion_tokens})
        return response.content
    except Exception as e:
        logger.error(f"[SUMMARIZER] LLM invocation failed: {e}")
        return "Извините, произошла ошибка при генерации ответа."

