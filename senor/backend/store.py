"""JSON-хранилище настроек и данных приложения.

Файлы лежат в QStandardPaths.AppConfigLocation (обычно
~/.config/senor на Linux, ~/Library/Preferences/senor на macOS).
Переменная SENOR_CONFIG_DIR переопределяет каталог (нужно тестам).
"""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

from PySide6.QtCore import QStandardPaths


def config_dir() -> Path:
    override = os.environ.get("SENOR_CONFIG_DIR")
    if override:
        path = Path(override)
    else:
        base = QStandardPaths.writableLocation(QStandardPaths.AppConfigLocation)
        path = Path(base) if base else Path.home() / ".config" / "senor"
    path.mkdir(parents=True, exist_ok=True)
    return path


def load_json(name: str, default: Any) -> Any:
    path = config_dir() / name
    try:
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return default
    return data if isinstance(data, type(default)) else default


def save_json(name: str, data: Any) -> None:
    path = config_dir() / name
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
