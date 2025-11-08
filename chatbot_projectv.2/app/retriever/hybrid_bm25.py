# app/retriever/hybrid_bm25.py
# Purpose: BM25 retriever to complement FAISS for hybrid similarity+score search.

from typing import List, Dict
from langchain_community.retrievers import BM25Retriever
from langchain.docstore.document import Document

def build_bm25(docs: List[Document]) -> BM25Retriever:
    retriever = BM25Retriever.from_documents(docs)
    retriever.k = 10
    return retriever

def bm25_top_k(retriever: BM25Retriever, query: str, top_k: int) -> List[Document]:
    retriever.k = top_k
    return retriever.invoke(query)