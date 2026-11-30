"""Точка входа Senor: QML-интерфейс + backend."""
from __future__ import annotations

import os
import sys
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from .backend.app import APP_VERSION, AppController
from .backend.logging_setup import setup_logging
from . import i18n
from .backend.navigation import install as install_navigation

UI_DIR = Path(__file__).resolve().parent / "ui"


def create_engine(controller: AppController) -> QQmlApplicationEngine:
    engine = QQmlApplicationEngine()
    # Контроллер живёт ровно столько же, сколько движок: это убирает
    # ошибки «App is null» при разрушении QML-сцены.
    controller.setParent(engine)
    controller.attach_engine(engine)
    engine.addImportPath(str(UI_DIR))
    engine.rootContext().setContextProperty("App", controller)
    engine.load(QUrl.fromLocalFile(str(UI_DIR / "SenorUI" / "Main.qml")))
    return engine


def main() -> int:
    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")
    log = setup_logging()
    log.info("Senor %s: запуск", APP_VERSION)
    app = QGuiApplication(sys.argv)
    app.setOrganizationName("Senor")
    app.setApplicationName("Senor")
    app.setApplicationVersion(APP_VERSION)

    controller = AppController()
    i18n.install(app, i18n.resolve_language(controller.settings.language))
    engine = create_engine(controller)
    if not engine.rootObjects():
        log.error("Не удалось загрузить QML-интерфейс")
        print("Не удалось загрузить QML-интерфейс", file=sys.stderr)
        return 1
    install_navigation(engine.rootObjects()[0], app)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
