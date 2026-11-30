import time

import pytest
from PySide6.QtCore import QCoreApplication

from senor.backend import discovery


def test_parse_plain_discovery_output():
    text = """
    Discovered:
    192.168.1.42 PS5
    PlayStation 4 192.168.1.57
    """
    found = discovery.parse_output(text)
    addresses = [item["address"] for item in found]
    assert addresses == ["192.168.1.42", "192.168.1.57"]
    assert found[0]["model"] == "PS5"
    assert found[1]["model"] == "PS4"


def test_parse_deduplicates():
    assert len(discovery.parse_output("192.168.1.42\n192.168.1.42\n")) == 1


def test_parse_ignores_garbage():
    assert discovery.parse_output("no hosts here\n") == []


def test_scan_falls_back_to_demo(monkeypatch):
    monkeypatch.setattr(discovery, "find_cli", lambda: None)
    service = discovery.Discovery()
    service._run()
    assert service.demo is True
    assert "демо" in service.status
    result = service.take_result()
    assert len(result) == len(discovery.DEMO_CONSOLES)
    assert service.take_result() == []


def test_scan_uses_cli_when_available(monkeypatch):
    monkeypatch.setattr(discovery, "find_cli", lambda: "/usr/bin/chiaki-cli")
    monkeypatch.setattr(discovery.Discovery, "_discover_once", lambda self, cli: [
        {"name": "PS5", "model": "PS5", "address": "192.168.1.99", "status": "online"}
    ])
    service = discovery.Discovery()
    service._run()
    assert service.demo is False
    assert service.take_result()[0]["address"] == "192.168.1.99"


def test_cancel_stops_scan(monkeypatch, app):
    monkeypatch.setattr(discovery, "find_cli", lambda: "/usr/bin/chiaki-cli")

    def slow_once(self, cli):
        # имитируем долгий поиск, который отменяют
        for _ in range(50):
            if self._cancel.is_set():
                return None
            time.sleep(0.02)
        return []

    monkeypatch.setattr(discovery.Discovery, "_discover_once", slow_once)
    service = discovery.Discovery()
    cancelled = []
    service.cancelled.connect(lambda: cancelled.append(True))

    service.scan()
    assert service.busy is True
    time.sleep(0.05)
    service.cancel()
    service.wait(3.0)
    QCoreApplication.processEvents()

    assert service.busy is False
    assert service.status == "Поиск отменён"
    assert cancelled == [True]
    assert service.take_result() == []


def test_timeout_reports_error(monkeypatch):
    monkeypatch.setattr(discovery, "find_cli", lambda: "/usr/bin/chiaki-cli")

    def boom(self, cli):
        raise TimeoutError

    monkeypatch.setattr(discovery.Discovery, "_discover_once", boom)
    service = discovery.Discovery()
    service._run()
    assert service.busy is False
    assert "слишком много времени" in service.status
    assert service.take_result() == []


def test_cancel_when_idle_is_noop():
    service = discovery.Discovery()
    service.cancel()
    assert service.busy is False
