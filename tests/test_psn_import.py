from senor.backend import chiaki_import
from senor.backend.app import AppController


INI = """
[settings]
psn_auth_token=token-123
psn_account_id=aWQ6MTIz
psn_refresh_token=refresh-456
"""


def test_parse_psn_ini(tmp_path):
    path = tmp_path / "Chiaki.conf"
    path.write_text(INI, encoding="utf-8")
    data = chiaki_import.parse_psn_ini(path)
    assert data["token"] == "token-123"
    assert data["account_id"] == "aWQ6MTIz"
    assert data["refresh_token"] == "refresh-456"


def test_auto_import_on_start(config_dir, app, tmp_path, monkeypatch):
    path = tmp_path / "Chiaki.conf"
    path.write_text(INI, encoding="utf-8")
    monkeypatch.setenv("SENOR_CHIAKI_CONFIG", str(path))
    controller = AppController()
    assert controller.psn.hasToken is True


def test_manual_import_without_config(config_dir, app, monkeypatch):
    monkeypatch.delenv("SENOR_CHIAKI_CONFIG", raising=False)
    monkeypatch.setattr("senor.backend.chiaki_import.candidates", lambda: [])
    controller = AppController()
    assert controller.importPsnFromChiaki() is False
    assert controller.psn.hasToken is False
