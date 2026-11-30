"""Точка входа Senor: QML-интерфейс + backend."""
from __future__ import annotations

import os
import sys
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from .backend.app import APP_VERSION, AppController

UI_DIR = Path(__file__).resolve().parent / "ui"


def create_engine(controller: AppController) -> QQmlApplicationEngine:
    engine = QQmlApplicationEngine()
    engine.addImportPath(str(UI_DIR))
    engine.rootContext().setContextProperty("App", controller)
    engine.load(QUrl.fromLocalFile(str(UI_DIR / "SenorUI" / "Main.qml")))
    return engine


def main() -> int:
    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")
    app = QGuiApplication(sys.argv)
    app.setOrganizationName("Senor")
    app.setApplicationName("Senor")
    app.setApplicationVersion(APP_VERSION)

    controller = AppController()
    engine = create_engine(controller)
    if not engine.rootObjects():
        print("Не удалось загрузить QML-интерфейс", file=sys.stderr)
        return 1
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
