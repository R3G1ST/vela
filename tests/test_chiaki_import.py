import plistlib

from senor.backend import chiaki_import

INI = """
[registered_hosts]
1\\server_nickname=Гостиная PS5
1\\server_mac=001122334455
2\\server_nickname=Спальня PS4
2\\server_mac=aabbccddeeff

[manual_hosts]
1\\host=192.168.1.42
1\\nickname=PS5 у телевизора
2\\host=192.168.1.57
2\\nickname=
"""


def test_parse_ini_manual_and_registered(tmp_path):
    path = tmp_path / "Chiaki.conf"
    path.write_text(INI, encoding="utf-8")
    hosts = chiaki_import.parse_ini(path)
    names = {h["name"] for h in hosts}
    assert "PS5 у телевизора" in names
    assert "Гостиная PS5" in names
    assert "Спальня PS4" in names
    manual = next(h for h in hosts if h["name"] == "PS5 у телевизора")
    assert manual["address"] == "192.168.1.42"
    registered = next(h for h in hosts if h["name"] == "Гостиная PS5")
    assert registered["address"] == ""


def test_parse_ini_skips_empty_host(tmp_path):
    path = tmp_path / "Chiaki.conf"
    path.write_text("[manual_hosts]\n1\\nickname=Без адреса\n", encoding="utf-8")
    assert chiaki_import.parse_ini(path) == []


def test_parse_missing_file(tmp_path):
    assert chiaki_import.parse_ini(tmp_path / "nope.conf") == []


def test_parse_plist(tmp_path):
    path = tmp_path / "prefs.plist"
    data = {
        "manual_hosts": [
            {"host": "10.0.0.5", "nickname": "Кабинет"},
        ],
        "registered_hosts": {"1": {"server_nickname": "Зал"}},
    }
    path.write_bytes(plistlib.dumps(data))
    hosts = chiaki_import.parse_plist(path)
    assert {h["name"] for h in hosts} == {"Кабинет", "Зал"}
    assert next(h for h in hosts if h["name"] == "Кабинет")["address"] == "10.0.0.5"


def test_env_override(tmp_path, monkeypatch):
    path = tmp_path / "custom.conf"
    path.write_text(INI, encoding="utf-8")
    monkeypatch.setenv("SENOR_CHIAKI_CONFIG", str(path))
    hosts, found = chiaki_import.load_hosts()
    assert found == path
    assert len(hosts) == 4


def test_no_config(monkeypatch, tmp_path):
    monkeypatch.delenv("SENOR_CHIAKI_CONFIG", raising=False)
    monkeypatch.setattr(chiaki_import, "candidates", lambda: [tmp_path / "none.conf"])
    hosts, found = chiaki_import.load_hosts()
    assert hosts == [] and found is None
