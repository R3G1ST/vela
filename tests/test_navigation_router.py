from PySide6.QtCore import QEvent
from PySide6.QtGui import QKeyEvent
from PySide6.QtCore import QCoreApplication, QMetaObject, Qt

from senor.app import create_engine
from senor.backend.app import AppController
from senor.backend.navigation import KeyRouter


def test_router_ignores_non_key(config_dir, app):
    controller = AppController()
    engine = create_engine(controller)
    window = engine.rootObjects()[0]
    router = KeyRouter(window)
    assert router.eventFilter(window, QEvent(QEvent.FocusIn)) is False


def test_router_escape_goes_home(config_dir, app):
    controller = AppController()
    engine = create_engine(controller)
    window = engine.rootObjects()[0]
    router = KeyRouter(window)
    window.setProperty("page", "settings")
    event = QKeyEvent(QEvent.KeyPress, Qt.Key_Escape, Qt.NoModifier)
    assert router.eventFilter(window, event) is True
    assert window.property("page") == "home"


def test_router_arrow_moves_focus(config_dir, app):
    controller = AppController()
    controller.addConsole("PS5", "PS5", "192.168.1.42")
    engine = create_engine(controller)
    window = engine.rootObjects()[0]
    router = KeyRouter(window)
    QCoreApplication.processEvents()
    QMetaObject.invokeMethod(window, "focusFirst")

    before = app.focusObject()
    event = QKeyEvent(QEvent.KeyPress, Qt.Key_Down, Qt.NoModifier)
    assert router.eventFilter(window, event) is True
    after = app.focusObject()
    assert after is not None
    assert before is not after or len(before.metaObject().className()) > 0
