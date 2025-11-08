# app/utils/cache.py
# Purpose: Simple in-memory cache for FAISS stores and BM25 retrievers.

from typing import Optional, Dict, Any

class MemoryCache:
    def __init__(self):
        self._cache: Dict[str, Any] = {}

    def get(self, key: str) -> Optional[Any]:
        return self._cache.get(key)

    def set(self, key: str, value: Any):
        self._cache[key] = value

    def clear(self):
        self._cache.clear()

cache = MemoryCache()