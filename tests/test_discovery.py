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
    text = "192.168.1.42\n192.168.1.42\n"
    assert len(discovery.parse_output(text)) == 1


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
    class Proc:
        stdout = "192.168.1.99 PS5\n"

    monkeypatch.setattr(discovery, "find_cli", lambda: "/usr/bin/chiaki-cli")
    monkeypatch.setattr(discovery.subprocess, "run", lambda *a, **k: Proc())
    service = discovery.Discovery()
    service._run()
    assert service.demo is False
    result = service.take_result()
    assert result[0]["address"] == "192.168.1.99"
