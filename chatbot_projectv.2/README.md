# Kazakhstan Archival KB Chatbot (Kazakh/Russian)

## Overview
A multilingual Telegram chatbot answering questions on Kazakhstan’s archival legislation using local documents indexed by FAISS and BM25, with FastAPI + LangChain. Large chunking, hybrid retrieval, auto reindexing, in-memory caching, and webhook via ngrok.

## Quick start (Windows)
1. Install Python 3.10+.
2. `python -m venv .venv && .venv\Scripts\activate`
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill keys:
   - TELEGRAM_BOT_TOKEN
   - TELEGRAM_WEBHOOK_SECRET
   - OPENAI_API_KEY
   - NGROK_PUBLIC_URL
5. Put documents:
   - `app/data/kz_docs/` (.pdf/.docx/.txt)
   - `app/data/ru_docs/` (.pdf/.docx/.txt)
6. Initial indexing:
   - Start app: `python app/indexing/indexer.py` (optional manual run) or call `POST /reindex?lang=kz` and `POST /reindex?lang=ru`.
7. Start app: `python -m uvicorn app.main:app --reload`
8. Start ngrok: `ngrok http 8000` → copy public URL into `.env` as `NGROK_PUBLIC_URL`.
9. Set Telegram webhook: GET `http://localhost:8000/telegram/set_webhook`.
10. Chat with your bot on Telegram.

## Large chunking and 300k token mitigation
- Chunks of ~3800 characters with 400 overlap minimize truncation and preserve legal context.
- Hybrid FAISS + BM25 retrieval, reciprocal rank fusion, and LLM reranking keep top-5 highly relevant.
- If retrieved context exceeds ~12k chars, summarizer compresses into a concise brief to fit context windows.

## Model recommendations
- Use `gpt-4.1` for main answers (low temperature).
- Use `o3-mini` for summarization/rerank scoring.
- Consider `gpt-4o` for production cost/performance.

## Auto reindexing
- Watchdog monitors `app/data/kz_docs/` and `app/data/ru_docs/` and triggers reindexing on changes.
- In-memory caches warm after load for speed.

## Learning and improvement
- Q/A logged in `app/data/qa_history.jsonl`.
- Feedback logged in `app/data/feedback.jsonl`, adjusts fusion weighting over time.

## Similarity AND scores
- FAISS cosine similarity combined with BM25 lexical via reciprocal rank fusion.
- Optional LLM reranking provides final ordering.

## Answer language
- Auto-detects language and responds in the same language (Kazakh → Kazakh, Russian → Russian).

## Cloud/Ubuntu deployment
- Create a systemd service:
[Unit] Description=Archival KB Chatbot After=network.target
[Service] WorkingDirectory=/opt/chatbot_project EnvironmentFile=/opt/chatbot_project/.env ExecStart=/opt/chatbot_project/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 Restart=always User=chatbot Group=chatbot
[Install] WantedBy=multi-user.target

- Use a reverse proxy (Nginx) with HTTPS and configure Telegram webhook to public URL.
- Ensure the `indexes/` and `app/data/` paths have read/write permissions.

## On .txt vs .pdf/.docx
- `.txt` is preferable for clean ingestion, consistent encoding, and faster indexing.
- `.pdf` may have extraction inconsistencies; `.docx` generally good but may include layout artifacts.
- If possible, provide authoritative `.txt` versions for normative texts alongside original PDFs.

## Admin endpoints
- `GET /health` → health check
- `POST /reindex?lang=kz|ru` → manual reindex
- `POST /feedback` (params: question, answer, lang, rating, comment) → store feedback

## Notes
- Keep temperature low (0.1) and top-5 contexts for precise legal answers.
- Logs are informative; review for indexing stats and retrieval diagnostics.
