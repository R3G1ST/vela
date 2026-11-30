import socket
import threading

from vela.backend import netcheck


def test_tcp_probe_open_and_closed():
    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    port = server.getsockname()[1]

    thread = threading.Thread(target=lambda: server.accept(), daemon=True)
    thread.start()
    assert netcheck.tcp_probe("127.0.0.1", port) is True
    server.close()
    assert netcheck.tcp_probe("127.0.0.1", port) is False


def test_build_report_reports_local_network_block(monkeypatch):
    class Item:
        name = "PS5"
        address = "192.168.0.210"
        mac = "904748845764"

    class Consoles:
        count = 1

        def at(self, row):
            return Item()

    monkeypatch.setattr(netcheck, "local_interfaces", lambda: [])
    monkeypatch.setattr(netcheck, "arp_table", lambda: [])
    monkeypatch.setattr(netcheck, "tcp_error", lambda host, port=9295: 65)
    report = netcheck.build_report(Consoles())
    assert "блокирует локальную сеть" in report


def test_build_report_with_console(monkeypatch):
    class Item:
        name = "PS5-273"
        address = ""
        mac = "904748845764"

    class Consoles:
        count = 1

        def at(self, row):
            return Item()

    monkeypatch.setattr(netcheck, "local_interfaces", lambda: [{"name": "en0", "inet": "192.168.0.2", "broadcast": "192.168.0.255"}])
    monkeypatch.setattr(netcheck, "arp_table", lambda: ["? (192.168.0.5) at 90:47:48:84:57:64"])
    report = netcheck.build_report(Consoles())
    assert "en0" in report
    assert "PS5-273" in report
    assert "MAC в ARP: да" in report
    assert "Порт 9295" not in report  # IP не задан
