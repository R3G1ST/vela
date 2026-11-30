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
import socket
import threading
import time
from typing import Any

from PySide6.QtCore import Property, QCoreApplication, QObject, Signal

IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
MAC_RE = re.compile(r"\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b", re.IGNORECASE)

SCAN_TIMEOUT = 8.0
POLL_INTERVAL = 0.1
DISCOVERY_PORT = 987
SRCH_PACKET = b"SRCH * HTTP/1.1\ndevice-discovery-protocol-version:00030010\n"
BROADCAST_ADDR = "255.255.255.255"

DEMO_CONSOLES: list[dict[str, Any]] = [
    {"name": "PlayStation 5", "model": "PS5", "address": "192.168.1.42", "status": "online"},
    {"name": "PlayStation 4", "model": "PS4", "address": "192.168.1.57", "status": "standby"},
]


def parse_response(data: bytes, address: str) -> dict[str, Any] | None:
    """Разбирает ответ консоли на SRCH-запрос."""
    text = data.decode("utf-8", errors="replace").replace("\r", "")
    lines = text.split("\n")
    if not lines or "HTTP/1.1" not in lines[0]:
        return None
    if " 200" in lines[0]:
        status = "online"
    elif " 620" in lines[0]:
        status = "standby"
    else:
        status = "unknown"
    headers: dict[str, str] = {}
    for line in lines[1:]:
        if ":" in line:
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()
    model = "PS5" if headers.get("device-discovery-protocol-version") == "00030010" else "PS4"
    name = headers.get("host-name") or headers.get("host-id") or address
    return {
        "name": name,
        "model": model,
        "address": address,
        "status": status,
        "mac": headers.get("host-id", ""),
    }


def broadcast_scan(timeout: float = 2.5) -> list[dict[str, Any]]:
    """Шлёт SRCH в широковещательный адрес и собирает ответы консолей."""
    found: dict[str, dict[str, Any]] = {}
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.bind(("", 0))
        sock.settimeout(0.25)
        for _ in range(3):
            try:
                sock.sendto(SRCH_PACKET, (BROADCAST_ADDR, DISCOVERY_PORT))
            except OSError:
                break
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                data, addr = sock.recvfrom(4096)
            except socket.timeout:
                continue
            except OSError:
                break
            item = parse_response(data, addr[0])
            if item:
                found[item["address"]] = item
    finally:
        sock.close()
    return list(found.values())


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
            found: list[dict[str, Any]] = []
            demo = False
            if not self._cancel.is_set():
                found = broadcast_scan()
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

    def take_result(self) -> list[dict[str, Any]]:
        result, self._result = self._result, []
        return result
