# app/indexing/document_loader.py
# Purpose: Robust loader for PDF, DOCX, and TXT with text normalization.

import os
from typing import List, Tuple
from unstructured.partition.auto import partition
from PyPDF2 import PdfReader
from docx import Document

def load_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def load_pdf(path: str) -> str:
    try:
        reader = PdfReader(path)
        text = []
        for page in reader.pages:
            content = page.extract_text() or ""
            text.append(content)
        return "\n".join(text)
    except Exception:
        # Fallback to unstructured
        elements = partition(filename=path)
        return "\n".join(e.text for e in elements if hasattr(e, "text"))

def load_docx(path: str) -> str:
    try:
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs)
    except Exception:
        elements = partition(filename=path)
        return "\n".join(e.text for e in elements if hasattr(e, "text"))

def load_document(path: str) -> Tuple[str, dict]:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".txt":
        text = load_txt(path)
    elif ext == ".pdf":
        text = load_pdf(path)
    elif ext == ".docx":
        text = load_docx(path)
    else:
        raise ValueError(f"Unsupported extension: {ext}")

    meta = {
        "source": path,
        "filename": os.path.basename(path),
        "ext": ext,
    }
    # Normalize whitespace
    text = "\n".join(line.strip() for line in text.splitlines())
    return text, meta