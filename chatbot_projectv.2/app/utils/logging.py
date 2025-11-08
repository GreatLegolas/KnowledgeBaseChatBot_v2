# app/utils/logging.py
# Purpose: Configures structured logging used throughout the project.

import logging
import sys

def setup_logging():
    logger = logging.getLogger("archiv-kz-bot")
    logger.setLevel(logging.DEBUG)

    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)

    if not logger.handlers:
        logger.addHandler(handler)

    # Silence overly verbose loggers if needed
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("watchdog").setLevel(logging.INFO)

    return logger

logger = setup_logging()