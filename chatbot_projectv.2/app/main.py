# app/main.py
# Purpose: Start FastAPI app, mount routers, start watchdogs for auto-reindexing.

import uvicorn
from fastapi import FastAPI
from app.utils.logging import logger
from app.config import APP_HOST, APP_PORT, ENABLE_WATCHDOG
from app.routers.telegram_webhook import router as telegram_router
from app.routers.admin import router as admin_router
from app.indexing.watchers import start_watchers

app = FastAPI(title="KB Chatbot", version="1.0.0")
app.include_router(telegram_router)
app.include_router(admin_router)

observer_kz = None
observer_ru = None

@app.on_event("startup")
def on_startup():
    logger.info("[STARTUP] Application starting.")
    if ENABLE_WATCHDOG:
        global observer_kz, observer_ru
        observer_kz, observer_ru = start_watchers()

@app.on_event("shutdown")
def on_shutdown():
    logger.info("[SHUTDOWN] Application stopping.")
    try:
        if observer_kz:
            observer_kz.stop()
            observer_kz.join()
        if observer_ru:
            observer_ru.stop()
            observer_ru.join()
    except Exception:
        pass

if __name__ == "__main__":
    uvicorn.run("app.main:app", host=APP_HOST, port=APP_PORT, reload=True)