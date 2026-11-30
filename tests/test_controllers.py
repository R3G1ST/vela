from vela.backend import chiaki_import
from vela.backend.controllers import ControllersInfo

INI = """
[controller_mappings]
1\\vidpid=054c:0ce6
1\\controller_mapping=xxxx
2\\vidpid=054c:09cc
2\\controller_mapping=yyyy
"""


def test_parse_controller_ids(tmp_path, monkeypatch):
    path = tmp_path / "Chiaki.conf"
    path.write_text(INI, encoding="utf-8")
    monkeypatch.setenv("VELA_CHIAKI_CONFIG", str(path))
    ids, found = chiaki_import.load_controller_ids()
    assert found == path
    assert ids == ["054c:0ce6", "054c:09cc"]


def test_controllers_info(config_dir, app, tmp_path, monkeypatch):
    path = tmp_path / "Chiaki.conf"
    path.write_text(INI, encoding="utf-8")
    monkeypatch.setenv("VELA_CHIAKI_CONFIG", str(path))
    info = ControllersInfo()
    assert info.hasConfig is True
    assert info.count == 2
    assert "054c:0ce6" in info.ids
    assert "2" in info.summary


def test_missing_config(config_dir, app, monkeypatch):
    monkeypatch.delenv("VELA_CHIAKI_CONFIG", raising=False)
    monkeypatch.setattr(chiaki_import, "candidates", lambda: [])
    info = ControllersInfo()
    assert info.hasConfig is False
    assert "не найдена" in info.summary
