"""Поиск консолей в локальной сети.

Использует chiaki-cli (входит в chiaki-ng), если он установлен.
Иначе возвращает демонстрационные консоли, чтобы интерфейс оставался
работоспособным без собранного ядра.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import threading
from typing import Any

from PySide6.QtCore import Property, QObject, Signal

IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
MAC_RE = re.compile(r"\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b", re.IGNORECASE)

DEMO_CONSOLES: list[dict[str, Any]] = [
    {"name": "PlayStation 5", "model": "PS5", "address": "192.168.1.42", "status": "online"},
    {"name": "PlayStation 4", "model": "PS4", "address": "192.168.1.57", "status": "standby"},
]


def parse_output(text: str) -> list[dict[str, Any]]:
    """Разбирает вывод `chiaki-cli discover` в список консолей.

    Формат вывода менялся между версиями, поэтому разбор намеренно
    терпимый: ищем строки с IPv4 и, если есть, MAC/имя.
    """
    found: list[dict[str, Any]] = []
    seen: set[str] = set()
    for line in text.splitlines():
        match = IP_RE.search(line)
        if not match:
            continue
        address = match.group(0)
        if address in seen:
            continue
        seen.add(address)
        low = line.lower()
        if "ps4" in low or "playstation 4" in low:
            model = "PS4"
        else:
            model = "PS5"
        name = "PlayStation 5" if model == "PS5" else "PlayStation 4"
        host = line.split(address)[0].strip(" \t-:|")
        if host and len(host) < 40 and not MAC_RE.search(host):
            name = host
        found.append({"name": name, "model": model, "address": address, "status": "online"})
    return found


def find_cli() -> str | None:
    for candidate in ("chiaki-cli", "chiaki4deck", "chiaki-ng", "chiaki"):
        path = shutil.which(candidate)
        if path:
            return path
    return None


class Discovery(QObject):
    started = Signal()
    finished = Signal(int, bool)  # количество, демо-режим
    statusChanged = Signal()
    failed = Signal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._busy = False
        self._status = "Готово к поиску"
        self._demo = False
        self._result: list[dict[str, Any]] = []

    @Property(bool, notify=statusChanged)
    def busy(self) -> bool:
        return self._busy

    @Property(str, notify=statusChanged)
    def status(self) -> str:
        return self._status

    @Property(bool, notify=statusChanged)
    def demo(self) -> bool:
        return self._demo

    @Property(bool, notify=statusChanged)
    def cliAvailable(self) -> bool:
        return find_cli() is not None

    def set_status(self, text: str) -> None:
        if text != self._status:
            self._status = text
            self.statusChanged.emit()

    def scan(self) -> None:
        if self._busy:
            return
        self._busy = True
        self._status = "Поиск консолей в локальной сети…"
        self.statusChanged.emit()
        self.started.emit()
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self) -> None:
        try:
            cli = find_cli()
            found: list[dict[str, Any]] = []
            demo = False
            if cli:
                try:
                    proc = subprocess.run(
                        [cli, "discover"],
                        capture_output=True,
                        text=True,
                        timeout=8,
                        check=False,
                    )
                    found = parse_output(proc.stdout)
                except (OSError, subprocess.SubprocessError):
                    found = []
            if not found:
                found = [dict(item) for item in DEMO_CONSOLES]
                demo = True
            self._result = found
            self._demo = demo
            self._status = (
                f"Найдено консолей: {len(found)} (демо-режим: chiaki-cli не найден)"
                if demo
                else f"Найдено консолей: {len(found)}"
            )
        except Exception as exc:  # pragma: no cover - защитный сценарий
            self._result = []
            self._demo = False
            self._status = "Ошибка поиска"
            self.failed.emit(str(exc))
        finally:
            self._busy = False
            self.statusChanged.emit()
            self.finished.emit(len(self._result), self._demo)

    def take_result(self) -> list[dict[str, Any]]:
        result, self._result = self._result, []
        return result
