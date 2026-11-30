from vela.backend.app import AppController


def test_add_and_remove_console(config_dir, app):
    controller = AppController()
    assert controller.addConsole("  ", "PS5", "") is False
    assert controller.addConsole("Гостиная", "PS5", "192.168.1.42") is True
    assert controller.consoles.count == 1
    controller.removeConsole(0)
    assert controller.consoles.count == 0


def test_discovery_result_is_added(config_dir, app, monkeypatch):
    controller = AppController()
    monkeypatch.setattr(
        controller._discovery,
        "take_result",
        lambda: [{"name": "PS5", "model": "PS5", "address": "10.0.0.5", "status": "online"}],
    )
    controller._on_discovery_finished(1, False)
    assert controller.consoles.count == 1
    assert controller.consoles.at(0).address == "10.0.0.5"

    # повторный вызов не дублирует консоль
    controller._on_discovery_finished(1, False)
    assert controller.consoles.count == 1


def test_psn_slots(config_dir, app):
    controller = AppController()
    controller.setPsnToken("token", "aWQ6MQ==")
    assert controller.psn.hasToken is True
    controller.clearPsn()
    assert controller.psn.hasToken is False


def test_open_chiaki(config_dir, app, monkeypatch):
    monkeypatch.setenv("VELA_CHIAKI_BIN", "/bin/true")
    controller = AppController()
    toasts = []
    controller.toast.connect(toasts.append)
    controller.openChiaki()
    assert toasts and "chiaki-ng" in toasts[0]


def test_chiaki_name_persists(config_dir):
    from vela.backend.consoles import ConsoleListModel

    model = ConsoleListModel()
    model.add("Дом", "PS5", "192.168.1.42", chiaki_name="PS5-Home")
    again = ConsoleListModel()
    assert again.at(0).chiakiName == "PS5-Home"
    assert again.at(0).streamName == "PS5-Home"


def test_play_waits_for_discovery(config_dir, app, monkeypatch):
    monkeypatch.setenv("VELA_CHIAKI_BIN", "/bin/true")
    controller = AppController()
    controller._consoles.add("PS5-273", "PS5", "", chiaki_name="PS5-273", mac="904748845764")

    scans = []
    monkeypatch.setattr(AppController, "scan", lambda self: scans.append(True))
    controller.play()
    assert scans == [True]
    assert controller._pending_play is True

    controller.consoles.current.update(address="192.168.1.42")
    toasts = []
    controller.toast.connect(toasts.append)
    controller._on_discovery_finished(0, False)
    from PySide6.QtCore import QCoreApplication

    QCoreApplication.processEvents()
    assert controller._pending_play is False
    assert any("Запуск" in t for t in toasts)


def test_failed_pending_play_reports_network(config_dir, app, monkeypatch):
    controller = AppController()
    controller._consoles.add("PS5-273", "PS5", "", chiaki_name="PS5-273", mac="904748845764")
    monkeypatch.setattr(AppController, "scan", lambda self: None)
    reports = []
    controller.networkReported.connect(reports.append)
    controller.play()
    controller._on_discovery_finished(0, False)
    assert reports and "Диагностика сети" in reports[0]


def test_short_stream_marks_standby_and_suggests_wake(config_dir, app):
    controller = AppController()
    controller._consoles.add(
        "PS5-273", "PS5", "192.168.0.210",
        chiaki_name="PS5-273", mac="904748845764", regist_key="edab4533",
        save=False,
    )
    toasts = []
    controller.toast.connect(toasts.append)
    controller._stream_started_at = __import__("time").monotonic() - 2
    controller._on_stream_finished(0)
    assert controller.consoles.current.status == "standby"
    assert any("Нажмите Play ещё раз" in t for t in toasts)
    assert controller._stream_started_at == 0.0


def test_long_stream_keeps_online_status(config_dir, app):
    controller = AppController()
    controller._consoles.add(
        "PS5-273", "PS5", "192.168.0.210",
        chiaki_name="PS5-273", mac="904748845764", regist_key="edab4533",
        save=False,
    )
    controller.consoles.current.set_status("online")
    controller._stream_started_at = __import__("time").monotonic() - 300
    controller._on_stream_finished(0)
    assert controller.consoles.current.status == "online"
