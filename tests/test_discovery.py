import time

import pytest

from vela.backend import discovery


def test_parse_broadcast_response():
    data = (
        b"HTTP/1.1 200 OK\n"
        b"host-id: AABBCCDDEEFF\n"
        b"host-name: PS5-Living\n"
        b"host-type: PS5\n"
        b"device-discovery-protocol-version: 00030010\n"
        b"system-version: 08050001\n"
    )
    item = discovery.parse_response(data, "192.168.1.42")
    assert item["name"] == "PS5-Living"
    assert item["model"] == "PS5"
    assert item["status"] == "online"
    assert item["address"] == "192.168.1.42"


def test_parse_standby_response():
    item = discovery.parse_response(b"HTTP/1.1 620 Standby\nhost-name: PS4\n", "10.0.0.2")
    assert item["status"] == "standby"
    assert item["model"] == "PS4"


def test_parse_bad_response():
    assert discovery.parse_response(b"garbage", "1.2.3.4") is None


def test_scan_uses_broadcast(monkeypatch):
    monkeypatch.setattr(
        discovery,
        "broadcast_scan",
        lambda: [{"name": "PS5", "model": "PS5", "address": "192.168.1.99", "status": "online"}],
    )
    service = discovery.Discovery()
    service._run()
    assert service.demo is False
    assert service.take_result()[0]["address"] == "192.168.1.99"


def test_scan_falls_back_to_demo(monkeypatch):
    monkeypatch.setattr(discovery, "broadcast_scan", lambda: [])
    service = discovery.Discovery()
    service._run()
    assert service.demo is True
    assert "демо" in service.status
    assert len(service.take_result()) == len(discovery.DEMO_CONSOLES)


def test_cancel_stops_scan(monkeypatch, app):
    def slow_scan():
        time.sleep(0.3)
        return []

    monkeypatch.setattr(discovery, "broadcast_scan", slow_scan)
    service = discovery.Discovery()
    cancelled = []
    service.cancelled.connect(lambda: cancelled.append(True))

    service.scan()
    assert service.busy is True
    time.sleep(0.05)
    service.cancel()
    service.wait(3.0)
    from PySide6.QtCore import QCoreApplication

    QCoreApplication.processEvents()

    assert service.busy is False
    assert service.status == "Поиск отменён"
    assert service.take_result() == []


def test_timeout_reports_error(monkeypatch):
    def boom():
        raise TimeoutError

    monkeypatch.setattr(discovery, "broadcast_scan", boom)
    service = discovery.Discovery()
    service._run()
    assert service.busy is False
    assert "слишком много времени" in service.status


def test_cancel_when_idle_is_noop():
    service = discovery.Discovery()
    service.cancel()
    assert service.busy is False
