import plistlib

from vela.backend import chiaki_import
from vela.backend.app import AppController


def _write_plist(path, hosts=True):
    data = {}
    if hosts:
        data.update(
            {
                "registered_hosts.size": 1,
                "registered_hosts.1.server_nickname": "PS5-273",
                "registered_hosts.1.server_mac": bytes.fromhex("904748845764"),
                "registered_hosts.1.target": 1000100,
            }
        )
    data.update(
        {
            "settings.psn_auth_token": "token",
            "settings.psn_account_id": "sU55MhTHkVc=",
            "settings.psn_refresh_token": "refresh",
        }
    )
    path.write_bytes(plistlib.dumps(data))


def test_flat_plist_hosts(tmp_path, monkeypatch):
    path = tmp_path / "prefs.plist"
    _write_plist(path)
    monkeypatch.setenv("VELA_CHIAKI_CONFIG", str(path))
    hosts, found = chiaki_import.load_hosts()
    assert found == path
    assert hosts[0]["name"] == "PS5-273"
    assert hosts[0]["mac"] == "904748845764"


def test_flat_plist_psn(tmp_path, monkeypatch):
    path = tmp_path / "prefs.plist"
    _write_plist(path, hosts=False)
    monkeypatch.setenv("VELA_CHIAKI_CONFIG", str(path))
    data, _ = chiaki_import.load_psn()
    assert data["token"] == "token"
    assert data["account_id"] == "sU55MhTHkVc="


def test_auto_import_and_mac_match(config_dir, app, tmp_path, monkeypatch):
    path = tmp_path / "prefs.plist"
    _write_plist(path)
    monkeypatch.setenv("VELA_CHIAKI_CONFIG", str(path))

    controller = AppController()
    assert controller.consoles.count == 1
    console = controller.consoles.at(0)
    assert console.chiakiName == "PS5-273"
    assert console.mac == "904748845764"
    assert console.address == ""

    controller._discovery.take_result = lambda: [
        {"name": "PS5", "model": "PS5", "address": "192.168.1.42", "status": "online", "mac": "90:47:48:84:57:64"}
    ]
    controller._on_discovery_finished(1, False)
    assert controller.consoles.count == 1
    assert console.address == "192.168.1.42"
    assert console.status == "online"
