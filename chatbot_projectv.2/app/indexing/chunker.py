# app/indexing/chunker.py
# Purpose: Create large character-based chunks (3000–4000) with overlap.

from typing import List, Dict

def chunk_text(text: str, metadata: Dict, chunk_size: int, overlap: int) -> List[Dict]:
    if not text:
        return []
    chunks = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + chunk_size, n)
        chunk = text[start:end]
        chunks.append({
            "text": chunk,
            "metadata": {
                **metadata,
                "chunk_start": start,
                "chunk_end": end,
                "chunk_size": end - start,
            }
        })
        if end == n:
            break
        start = max(0, end - overlap)
    return chunks