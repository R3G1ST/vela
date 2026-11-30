#!/usr/bin/env python3
"""Проверка переполнения текста на 1280×800 (Steam Deck).

Ищет видимые Text-элементы, у которых текст шире выделенной ширины,
нет переноса и нет многоточия.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")
os.environ.setdefault("VELA_CONFIG_DIR", "/tmp/vela-layout-check")

PAGES = ("home", "settings", "stream", "psn", "onboarding", "logs")


def overflowing_texts(window) -> list[str]:
    from PySide6.QtCore import QMetaObject

    QMetaObject.invokeMethod(window, "analyzeOverflow")
    value = window.property("overflowResult")
    if hasattr(value, "toVariant"):
        value = value.toVariant()
    return [str(item) for item in (value or [])]


def main() -> int:
    from PySide6.QtCore import QCoreApplication
    from PySide6.QtGui import QGuiApplication

    from vela.app import create_engine
    from vela.backend.app import AppController

    app = QGuiApplication(sys.argv)
    controller = AppController()
    controller.addConsole("PlayStation 5", "PS5", "192.168.1.42")
    engine = create_engine(controller)
    if not engine.rootObjects():
        print("QML не загрузился", file=sys.stderr)
        return 2
    window = engine.rootObjects()[0]
    window.resize(1280, 800)
    QCoreApplication.processEvents()

    failures = 0
    for page in PAGES:
        window.setProperty("page", page)
        QCoreApplication.processEvents()
        problems = overflowing_texts(window)
        for problem in problems:
            print(f"[{page}] {problem}")
        failures += len(problems)

    if failures:
        print(f"переполнений: {failures}")
        return 1
    print("ok: переполнений текста нет")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
