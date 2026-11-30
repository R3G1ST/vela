"""Поиск консолей в локальной сети.

Использует chiaki-cli (входит в chiaki-ng), если он установлен.
Иначе возвращает демонстрационные консоли, чтобы интерфейс оставался
работоспособным без собранного ядра.

Поиск можно отменить, а по истечении таймаута возвращается понятная
ошибка вместо зависшего состояния.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import threading
import time
from typing import Any

from PySide6.QtCore import Property, QCoreApplication, QObject, Signal

IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
MAC_RE = re.compile(r"\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b", re.IGNORECASE)

SCAN_TIMEOUT = 8.0
POLL_INTERVAL = 0.1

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
    cancelled = Signal()
    statusChanged = Signal()
    failed = Signal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._busy = False
        self._status = QCoreApplication.translate("backend", 'Готово к поиску')
        self._demo = False
        self._result: list[dict[str, Any]] = []
        self._cancel = threading.Event()
        self._thread: threading.Thread | None = None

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
        self._demo = False
        self._cancel = threading.Event()
        self._status = QCoreApplication.translate("backend", 'Поиск консолей в локальной сети…')
        self.statusChanged.emit()
        self.started.emit()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def cancel(self) -> None:
        """Просит текущий поиск остановиться."""
        if not self._busy:
            return
        self._cancel.set()

    def wait(self, timeout: float = 5.0) -> None:
        thread = self._thread
        if thread is not None:
            thread.join(timeout)

    def _finish_cancelled(self) -> None:
        self._result = []
        self._busy = False
        self._status = QCoreApplication.translate("backend", 'Поиск отменён')
        self.statusChanged.emit()
        self.cancelled.emit()

    def _run(self) -> None:
        try:
            cli = find_cli()
            found: list[dict[str, Any]] = []
            demo = False
            if cli:
                found = self._discover_once(cli) or []
                if self._cancel.is_set():
                    self._finish_cancelled()
                    return
            if not found:
                if self._cancel.is_set():
                    self._finish_cancelled()
                    return
                found = [dict(item) for item in DEMO_CONSOLES]
                demo = True
            self._result = found
            self._demo = demo
            self._status = (
                QCoreApplication.translate("backend", 'Найдено консолей: %1 (демо-режим: chiaki-cli не найден)').replace("%1", str(len(found)))
                if demo
                else QCoreApplication.translate("backend", 'Найдено консолей: %1').replace("%1", str(len(found)))
            )
            self._finished_ok(len(found), demo)
        except TimeoutError:
            self._result = []
            self._busy = False
            self._status = QCoreApplication.translate("backend", 'Поиск занял слишком много времени. Попробуйте ещё раз.')
            self.statusChanged.emit()
            self.finished.emit(0, False)
        except Exception as exc:  # pragma: no cover - защитный сценарий
            self._result = []
            self._busy = False
            self._status = QCoreApplication.translate("backend", 'Ошибка поиска')
            self.statusChanged.emit()
            self.failed.emit(str(exc))
        finally:
            self._thread = None

    def _finished_ok(self, count: int, demo: bool) -> None:
        self._busy = False
        self.statusChanged.emit()
        self.finished.emit(count, demo)

    def _discover_once(self, cli: str) -> list[dict[str, Any]] | None:
        """Запускает chiaki-cli discover с возможностью отмены.

        Возвращает None, если поиск отменён, и бросает TimeoutError по таймауту.
        """
        proc = subprocess.Popen(
            [cli, "discover"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        deadline = time.monotonic() + SCAN_TIMEOUT
        try:
            while proc.poll() is None:
                if self._cancel.is_set():
                    self._terminate(proc)
                    return None
                if time.monotonic() > deadline:
                    self._terminate(proc)
                    raise TimeoutError("chiaki-cli discover timeout")
                time.sleep(POLL_INTERVAL)
            output = proc.stdout.read() if proc.stdout else ""
            return parse_output(output)
        finally:
            if proc.poll() is None:
                self._terminate(proc)

    @staticmethod
    def _terminate(proc: subprocess.Popen) -> None:
        try:
            proc.terminate()
            proc.wait(timeout=2)
        except (OSError, subprocess.SubprocessError):
            try:
                proc.kill()
            except OSError:
                pass

    def take_result(self) -> list[dict[str, Any]]:
        result, self._result = self._result, []
        return result
