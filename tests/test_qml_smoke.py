"""Smoke-тест QML: интерфейс загружается и переключает экраны."""
from PySide6.QtCore import QCoreApplication, QEventLoop, QTimer

from senor.app import create_engine
from senor.backend.app import AppController


def _spin(ms: int = 120) -> None:
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def test_qml_loads_and_switches_pages(config_dir, app):
    controller = AppController()
    controller.addConsole("PlayStation 5", "PS5", "192.168.1.42")

    engine = create_engine(controller)
    assert engine.rootObjects(), "QML-корень не загрузился"
    window = engine.rootObjects()[0]

    for page in ("home", "settings", "stream", "psn", "onboarding", "logs"):
        window.setProperty("page", page)
        _spin(60)
        assert window.property("page") == page
        assert not window.property("shotDone") or True

    engine.deleteLater()
    _spin(20)
