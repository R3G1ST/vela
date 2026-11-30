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
DISCOVERY_PORT_PS4 = 987
DISCOVERY_PORT_PS5 = 9302
DISCOVERY_PORTS = (DISCOVERY_PORT_PS5, DISCOVERY_PORT_PS4)
SRCH_PACKET = b"SRCH * HTTP/1.1\ndevice-discovery-protocol-version:00030010\n\x00"
BROADCAST_ADDR = "255.255.255.255"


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


def broadcast_targets() -> list[str]:
    """Направленные broadcast-адреса интерфейсов (255.255.255.255 часто
    недоступен на macOS/Wi-Fi)."""
    targets: list[str] = []
    try:
        import subprocess

        output = subprocess.run(["ifconfig"], capture_output=True, text=True, timeout=2).stdout
        for line in output.splitlines():
            if "broadcast" in line and "inet " in line:
                parts = line.split()
                for i, part in enumerate(parts):
                    if part == "broadcast" and i + 1 < len(parts):
                        targets.append(parts[i + 1])
    except (OSError, subprocess.SubprocessError):
        pass
    if BROADCAST_ADDR not in targets:
        targets.append(BROADCAST_ADDR)
    return targets


def broadcast_scan(timeout: float = 2.5) -> list[dict[str, Any]]:
    """Шлёт SRCH в широковещательные адреса и собирает ответы консолей."""
    found: dict[str, dict[str, Any]] = {}
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.bind(("", 0))
        sock.settimeout(0.25)
        for target in broadcast_targets():
            for port in DISCOVERY_PORTS:
                for _ in range(3):
                    try:
                        sock.sendto(SRCH_PACKET, (target, port))
                    except OSError:
                        continue
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                data, addr = sock.recvfrom(4096)
            except socket.timeout:
                continue
            except OSError:
                break
            if data.startswith(b"SRCH"):
                continue
            item = parse_response(data, addr[0])
            if item:
                found[item["address"]] = item
    finally:
        sock.close()
    return list(found.values())


def wakeup_packet(regist_key: str) -> bytes:
    key = (regist_key or "").strip()
    try:
        credential = int(key, 16)
    except ValueError:
        credential = 0
    return (
        "WAKEUP * HTTP/1.1\n"
        "client-type:vr\n"
        "auth-type:R\n"
        "model:w\n"
        "app-type:r\n"
        f"user-credential:{credential}\n"
        "device-discovery-protocol-version:00030010\n"
    ).encode() + b"\x00"


def send_wakeup(host: str, regist_key: str) -> None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.sendto(wakeup_packet(regist_key), (host, DISCOVERY_PORT_PS5))
        sock.sendto(wakeup_packet(regist_key), (host, DISCOVERY_PORT_PS5))
    finally:
        sock.close()


def wait_ready(host: str, timeout: float = 25.0) -> bool:
    """Шлёт SRCH напрямую консоли, пока она не ответит 200 (в сети)."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.settimeout(0.4)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            sock.sendto(SRCH_PACKET, (host, DISCOVERY_PORT_PS5))
            try:
                data, _addr = sock.recvfrom(4096)
            except socket.timeout:
                continue
            item = parse_response(data, host)
            if item and item.get("status") == "online":
                return True
        return False
    finally:
        sock.close()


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
            self._result = found
            self._demo = False
            self._status = (
                QCoreApplication.translate("backend", 'Найдено консолей: %1').replace("%1", str(len(found)))
                if found
                else QCoreApplication.translate("backend", 'Консоли не найдены. Проверьте, что консоль включена, в той же сети и у Vela есть доступ к локальной сети.')
            )
            self._finished_ok(len(found), False)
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
