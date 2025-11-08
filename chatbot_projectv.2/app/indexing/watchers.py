# app/indexing/watchers.py
# Purpose: Watch Kazakh/Russian folders and trigger reindexing on changes.

import time
from threading import Thread
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from app.config import DOCS_KZ_DIR, DOCS_RU_DIR, ALLOWED_EXTENSIONS, WATCH_DEBOUNCE_SECONDS
from app.indexing.indexer import build_or_update
from app.utils.logging import logger

class ReindexHandler(FileSystemEventHandler):
    def __init__(self, language: str):
        super().__init__()
        self.language = language
        self._last_trigger = 0.0

    def on_any_event(self, event):
        # Debounce rapid event bursts
        now = time.time()
        if now - self._last_trigger < WATCH_DEBOUNCE_SECONDS:
            return
        if event.is_directory:
            return
        # Only consider allowed extensions
        for ext in ALLOWED_EXTENSIONS:
            if event.src_path.lower().endswith(ext):
                logger.info(f"[WATCH] Detected change in {self.language} docs: {event.src_path}")
                self._last_trigger = now
                Thread(target=build_or_update, args=(self.language,), daemon=True).start()
                break

def start_watchers():
    observer_kz = Observer()
    observer_ru = Observer()

    handler_kz = ReindexHandler("kz")
    handler_ru = ReindexHandler("ru")

    observer_kz.schedule(handler_kz, DOCS_KZ_DIR, recursive=True)
    observer_ru.schedule(handler_ru, DOCS_RU_DIR, recursive=True)

    observer_kz.start()
    observer_ru.start()
    logger.info("[WATCH] Watchers started for Kazakh and Russian document folders.")
    return observer_kz, observer_ru