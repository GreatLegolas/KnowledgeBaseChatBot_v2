# app/indexing/faiss_store.py
# Purpose: Build/load FAISS vector stores with LangChain embeddings.

from pathlib import Path
import os
from typing import List, Dict, Tuple
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document
from langchain_openai import OpenAIEmbeddings
from app.utils.logging import logger
import tiktoken

def build_faiss(texts, metadatas, index_dir, openai_api_key):
    if not texts:
        logger.warning("[FAISS] No texts provided for indexing.")
        return None

    Path(index_dir).mkdir(parents=True, exist_ok=True)
    logger.info(f"[FAISS] Index directory ensured: {index_dir}")

    embeddings = OpenAIEmbeddings(openai_api_key=openai_api_key)
    enc = tiktoken.encoding_for_model("text-embedding-ada-002")

    # Estimate token count
    token_count = sum(len(enc.encode(text)) for text in texts)
    logger.info(f"[FAISS] Total token count: {token_count}")

    # Build Document objects
    documents = [
        Document(page_content=text, metadata=metadata)
        for text, metadata in zip(texts, metadatas)
        if isinstance(text, str) and text.strip()
    ]

    # Build FAISS index in batches
    batch_size = 50
    vectorstore = None

    for i in range(0, len(documents), batch_size):
        batch_docs = documents[i:i + batch_size]
        logger.info(f"[FAISS] Embedding batch {i // batch_size + 1}: {len(batch_docs)} documents")

        if vectorstore is None:
            vectorstore = FAISS.from_documents(batch_docs, embeddings)
        else:
            vectorstore.add_documents(batch_docs)

    # Save index
    try:
        vectorstore.save_local(index_dir)
        logger.info(f"[FAISS] Index saved to: {index_dir}")
        return vectorstore
    except Exception as e:
        logger.error(f"[FAISS] Failed to save index: {e}")
        return None

def load_faiss(index_dir: str, openai_api_key: str) -> Tuple[FAISS, bool]:
    """
    Returns (vectorstore, loaded_from_disk). If no index exists, returns (None, False).
    """
    if not os.path.isdir(index_dir):
        return None, False
    try:
        embeddings = OpenAIEmbeddings(api_key=openai_api_key)
        vs = FAISS.load_local(index_dir, embeddings, allow_dangerous_deserialization=True)
        return vs, True
    except Exception:
        return None, False

def to_langchain_docs(docs: List[Dict]) -> List[Document]:
    return [Document(page_content=d["text"], metadata=d["metadata"]) for d in docs]