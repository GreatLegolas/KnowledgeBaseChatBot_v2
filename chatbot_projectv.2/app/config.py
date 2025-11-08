# app/config.py
# Purpose: Centralized configuration and constants for the project.

import os
from dotenv import load_dotenv

load_dotenv()

# --- App settings ---
APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT = int(os.getenv("APP_PORT", "8000"))

# --- Telegram settings ---
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_WEBHOOK_SECRET = os.getenv("TELEGRAM_WEBHOOK_SECRET", "")
NGROK_PUBLIC_URL = os.getenv("NGROK_PUBLIC_URL", "")  # e.g., https://abcd1234.ngrok.io

# --- Paths ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "app", "data")
DOCS_KZ_DIR = os.path.join(DATA_DIR, "kz_docs")
DOCS_RU_DIR = os.path.join(DATA_DIR, "ru_docs")
INDEX_DIR = os.path.join(BASE_DIR, "indexes")
INDEX_KZ_DIR = os.path.join(INDEX_DIR, "kz")
INDEX_RU_DIR = os.path.join(INDEX_DIR, "ru")

QA_HISTORY_PATH = os.path.join(DATA_DIR, "qa_history.jsonl")
FEEDBACK_PATH = os.path.join(DATA_DIR, "feedback.jsonl")

# --- Indexing / chunking ---
CHUNK_SIZE = 3800  # characters, large windows as requested
CHUNK_OVERLAP = 400  # to preserve cross-boundary context
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

# --- Retrieval hyperparameters ---
TOP_K_SIM = 12        # initial top-k from FAISS
TOP_K_BM25 = 12       # initial top-k from BM25
TOP_K_FUSED = 8       # fused set before LLM rerank
TOP_K_FINAL = 5       # final set passed to LLM

# --- LLM settings ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL_MAIN = os.getenv("LLM_MODEL_MAIN", "gpt-4.1")
LLM_MODEL_SUMMARIZER = os.getenv("LLM_MODEL_SUMMARIZER", "o3-mini")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.1"))  # low temp for legal precision
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "1800"))     # response budget

# --- Rerank / scoring ---
ENABLE_LLM_RERANK = True
RECIPROCAL_RANK_WEIGHT = 0.5  # fusion weight tuning learned over time

# --- Caching ---
ENABLE_IN_MEMORY_CACHE = True

# --- Watcher ---
ENABLE_WATCHDOG = True
WATCH_DEBOUNCE_SECONDS = 2.0

# --- Security ---
ALLOWED_WEBHOOK_SECRET_HEADER = "X-Telegram-Secret"