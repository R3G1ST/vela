"""Логирование в файл с ротацией.

Файл: <config>/logs/senor.log, 1 МБ × 3 бэкапа.
"""
from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from .store import config_dir

MAX_BYTES = 1_000_000
BACKUP_COUNT = 3
FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def log_path():
    return config_dir() / "logs" / "senor.log"


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    path = log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("senor")
    logger.setLevel(level)

    # Пересоздаём обработчики, если каталог конфигурации сменился (тесты).
    for handler in list(logger.handlers):
        target = getattr(handler, "baseFilename", None)
        if target and target != str(path):
            logger.removeHandler(handler)
            handler.close()

    if not any(isinstance(h, RotatingFileHandler) for h in logger.handlers):
        file_handler = RotatingFileHandler(
            path, maxBytes=MAX_BYTES, backupCount=BACKUP_COUNT, encoding="utf-8"
        )
        file_handler.setFormatter(logging.Formatter(FORMAT))
        logger.addHandler(file_handler)

        stream = logging.StreamHandler()
        stream.setFormatter(logging.Formatter(FORMAT))
        logger.addHandler(stream)

    return logger


def get_logger(name: str = "senor") -> logging.Logger:
    return logging.getLogger(name)
