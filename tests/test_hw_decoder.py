import plistlib

from vela.backend import chiaki_import


def test_core_value_mapping():
    assert chiaki_import.core_hw_decoder("none") == ""
    assert chiaki_import.core_hw_decoder("auto") == "auto"
    assert chiaki_import.core_hw_decoder("videotoolbox") == "videotoolbox"
    assert chiaki_import.core_hw_decoder("мусор") == ""


def test_set_hw_decoder_plist(tmp_path, monkeypatch):
    path = tmp_path / "prefs.plist"
    path.write_bytes(plistlib.dumps({"settings.psn_auth_token": "x"}))
    monkeypatch.setenv("VELA_CHIAKI_CONFIG", str(path))
    assert chiaki_import.set_hw_decoder("none") is True
    data = plistlib.loads(path.read_bytes())
    assert data["settings.hw_decoder"] == ""
    assert data["settings.psn_auth_token"] == "x"


def test_set_hw_decoder_auto_plist(tmp_path, monkeypatch):
    path = tmp_path / "prefs.plist"
    path.write_bytes(plistlib.dumps({"settings.psn_auth_token": "x"}))
    monkeypatch.setenv("VELA_CHIAKI_CONFIG", str(path))
    assert chiaki_import.set_hw_decoder("auto") is True
    assert plistlib.loads(path.read_bytes())["settings.hw_decoder"] == "auto"


def test_set_hw_decoder_missing_config(tmp_path, monkeypatch):
    monkeypatch.setenv("VELA_CHIAKI_CONFIG", str(tmp_path / "none.plist"))
    assert chiaki_import.set_hw_decoder("none") is False


def test_default_config_paths_include_real_chiaki_plist():
    names = [p.name for p in chiaki_import.candidates()]
    assert "com.chiaki.Chiaki.plist" in names
