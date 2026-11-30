from PySide6.QtCore import Q_ARG, QCoreApplication, QMetaObject
from PySide6.QtGui import QGuiApplication

from senor.app import create_engine
from senor.backend.app import AppController


def _focus_class():
    obj = QGuiApplication.focusObject()
    return obj.metaObject().className() if obj is not None else ""


def test_arrow_navigation_moves_focus(config_dir, app):
    controller = AppController()
    controller.addConsole("PlayStation 5", "PS5", "192.168.1.42")
    engine = create_engine(controller)
    window = engine.rootObjects()[0]
    QCoreApplication.processEvents()
    QMetaObject.invokeMethod(window, "focusFirst")

    classes = {_focus_class()}
    for _ in range(6):
        QMetaObject.invokeMethod(window, "moveFocus", Q_ARG("QVariant", 1))
        classes.add(_focus_class())
    assert len(classes) >= 2


def test_escape_returns_home(config_dir, app):
    controller = AppController()
    engine = create_engine(controller)
    window = engine.rootObjects()[0]

    window.setProperty("page", "settings")
    QMetaObject.invokeMethod(window, "goBack")
    assert window.property("page") == "home"
