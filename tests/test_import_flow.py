from senor.backend.app import AppController


def test_import_adds_and_dedupes(config_dir, app, tmp_path, monkeypatch):
    path = tmp_path / "Chiaki.conf"
    path.write_text(
        "[manual_hosts]\n1\\host=192.168.1.42\n1\\nickname=Гостиная\n"
        "[registered_hosts]\n1\\server_nickname=Спальня\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("SENOR_CHIAKI_CONFIG", str(path))

    controller = AppController()
    assert controller.importFromChiaki() == 2
    assert controller.consoles.count == 2

    # повторный импорт ничего не добавляет
    assert controller.importFromChiaki() == 0
    assert controller.consoles.count == 2


def test_import_without_config(config_dir, app, monkeypatch):
    monkeypatch.delenv("SENOR_CHIAKI_CONFIG", raising=False)
    monkeypatch.setattr("senor.backend.chiaki_import.candidates", lambda: [])
    controller = AppController()
    assert controller.importFromChiaki() == 0
    assert controller.consoles.count == 0
