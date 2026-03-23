# ============================================================
# utils/logger.py — Centralized logging configuration
# Sets up console + file handlers with proper formatting
# ============================================================

import logging
import logging.handlers
import os
from config import settings


def setup_logging():
    """
    Configure root logger with:
    - Console handler (stdout)
    - Rotating file handler (logs/bot.log, 5MB × 3 backups)
    """
    os.makedirs("logs", exist_ok=True)

    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    # Formatter with timestamp, level, logger name, message
    fmt = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    root = logging.getLogger()
    root.setLevel(log_level)

    # Console handler
    console = logging.StreamHandler()
    console.setFormatter(fmt)
    root.addHandler(console)

    # Rotating file handler
    file_handler = logging.handlers.RotatingFileHandler(
        "logs/bot.log",
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(fmt)
    root.addHandler(file_handler)

    # Suppress noisy third-party loggers
    logging.getLogger("aiohttp").setLevel(logging.WARNING)
    logging.getLogger("aiogram").setLevel(logging.WARNING)

    logging.info("✅ Logging configured | level=%s", settings.LOG_LEVEL)
