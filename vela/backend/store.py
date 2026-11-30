"""JSON-хранилище настроек и данных приложения.

Файлы лежат в QStandardPaths.AppConfigLocation (обычно
~/.config/vela на Linux, ~/Library/Preferences/vela на macOS).
Переменная VELA_CONFIG_DIR переопределяет каталог (нужно тестам).
"""
from __future__ import annotations

import json
import logging
import os
import tempfile
import time
from pathlib import Path
from typing import Any

from PySide6.QtCore import QStandardPaths


def config_dir() -> Path:
    override = os.environ.get("VELA_CONFIG_DIR")
    if override:
        path = Path(override)
    else:
        base = QStandardPaths.writableLocation(QStandardPaths.AppConfigLocation)
        path = Path(base) if base else Path.home() / ".config" / "vela"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _quarantine(path: Path) -> None:
    """Откладывает повреждённый файл в сторону, чтобы он не мешал работе."""
    stamp = time.strftime("%Y%m%d-%H%M%S")
    target = path.with_name(f"{path.name}.corrupt-{stamp}")
    try:
        path.replace(target)
        logging.getLogger("vela.store").warning(
            "повреждённый файл %s сохранён как %s", path.name, target.name
        )
    except OSError:
        logging.getLogger("vela.store").exception("не удалось сохранить копию %s", path)


def load_json(name: str, default: Any) -> Any:
    path = config_dir() / name
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
    except json.JSONDecodeError:
        _quarantine(path)
        return default
    except OSError:
        return default
    if not isinstance(data, type(default)):
        _quarantine(path)
        return default
    return data


def save_json(name: str, data: Any) -> None:
    path = config_dir() / name
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
