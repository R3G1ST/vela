import plistlib

from vela.backend import chiaki_import


def test_set_hw_decoder_plist(tmp_path, monkeypatch):
    path = tmp_path / "prefs.plist"
    path.write_bytes(plistlib.dumps({"settings.psn_auth_token": "x"}))
    monkeypatch.setenv("VELA_CHIAKI_CONFIG", str(path))
    assert chiaki_import.set_hw_decoder("none") is True
    data = plistlib.loads(path.read_bytes())
    assert data["settings.hw_decoder"] == "none"
    assert data["settings.psn_auth_token"] == "x"


def test_set_hw_decoder_missing_config(tmp_path, monkeypatch):
    monkeypatch.setenv("VELA_CHIAKI_CONFIG", str(tmp_path / "none.plist"))
    assert chiaki_import.set_hw_decoder("none") is False
