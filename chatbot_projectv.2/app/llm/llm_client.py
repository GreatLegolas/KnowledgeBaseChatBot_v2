# app/llm/llm_client.py
# Purpose: Unified LLM client with low temperature and predictable outputs.

from langchain_openai import ChatOpenAI
from app.config import OPENAI_API_KEY, LLM_MODEL_MAIN, LLM_TEMPERATURE, LLM_MAX_TOKENS
from app.utils.logging import logger

def get_llm():
    llm = ChatOpenAI(
        api_key=OPENAI_API_KEY,
        model=LLM_MODEL_MAIN,
        temperature=LLM_TEMPERATURE,
        max_tokens=LLM_MAX_TOKENS,
    )
    return llm

class SimpleLLMScorer:
    """
    Minimal interface to allow 'predict' for reranking scoring.
    """
    def __init__(self):
        self.llm = ChatOpenAI(
            api_key=OPENAI_API_KEY,
            model=LLM_MODEL_MAIN,
            temperature=0.0,
            max_tokens=400,
        )

    def predict(self, prompt: str) -> str:
        try:
            resp = self.llm.invoke(prompt)
            if hasattr(resp, "content"):
                return resp.content
            return str(resp)
        except Exception as e:
            logger.error(f"[LLM] Scoring error: {e}")
            return ""