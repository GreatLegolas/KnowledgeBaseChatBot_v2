# app/indexing/indexer.py
# Purpose: Full indexing pipeline (load, chunk, embed, persist) for Kazakh and Russian.

import os
from typing import List, Dict
from app.utils.logging import logger
from app.config import (
    DOCS_KZ_DIR, DOCS_RU_DIR, INDEX_KZ_DIR, INDEX_RU_DIR,
    CHUNK_SIZE, CHUNK_OVERLAP, ALLOWED_EXTENSIONS, OPENAI_API_KEY
)
from app.utils.file_utils import list_files, ensure_dirs
from app.indexing.document_loader import load_document
from app.indexing.chunker import chunk_text
from app.indexing.faiss_store import build_faiss, load_faiss

def build_or_update(language: str):
    """
    language: 'kz' or 'ru'
    Scans folder, builds or updates FAISS index. Currently rebuilds on changes for clarity.
    """
    assert language in ("kz", "ru")
    docs_dir = DOCS_KZ_DIR if language == "kz" else DOCS_RU_DIR
    logger.info(f"[INDEX] Looking for documents in: {docs_dir}")

    index_dir = INDEX_KZ_DIR if language == "kz" else INDEX_RU_DIR

    ensure_dirs(docs_dir, index_dir)

    logger.info(f"[INDEX] Starting indexing for '{language}' from {docs_dir} -> {index_dir}")

    file_paths = list_files(docs_dir, ALLOWED_EXTENSIONS)
    if not file_paths:
        logger.warning(f"[INDEX] No documents found in {docs_dir}")
        return

    all_chunks: List[Dict] = []
    for path in file_paths:
        try:
            text, meta = load_document(path)
            chunks = chunk_text(text, meta, CHUNK_SIZE, CHUNK_OVERLAP)
            all_chunks.extend(chunks)
            logger.debug(f"[INDEX] {path}: {len(chunks)} chunks")
        except Exception as e:
            logger.error(f"[INDEX] Failed to load {path}: {e}")

    # Build FAISS
    texts = [chunk["text"] for chunk in all_chunks if isinstance(chunk.get("text"), str) and chunk["text"].strip()]
    metadatas = [chunk.get("metadata", {}) for chunk in all_chunks]

    vs = build_faiss(texts, metadatas, index_dir, OPENAI_API_KEY)
    logger.info(f"[INDEX] Completed index for '{language}', chunks={len(all_chunks)} at {index_dir}")

def ensure_index_loaded(language: str):
    """
    Ensures the FAISS index exists and is loadable, building it if needed.
    """
    index_dir = INDEX_KZ_DIR if language == "kz" else INDEX_RU_DIR
    vs, loaded = load_faiss(index_dir, OPENAI_API_KEY)
    if not loaded:
        logger.info(f"[INDEX] No existing index for '{language}'. Building now.")
        build_or_update(language)
        vs, loaded = load_faiss(index_dir, OPENAI_API_KEY)
    return vs

if __name__ == "__main__":
    import os
    from app.indexing.indexer import build_or_update

    # Load environment variables if needed
    from dotenv import load_dotenv
    load_dotenv()

    # Index both languages
    logger.info("[INDEX] Starting manual indexing for 'ru'")
    build_or_update("ru")

    logger.info("[INDEX] Starting manual indexing for 'kz'")
    build_or_update("kz")