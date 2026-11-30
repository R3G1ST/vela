#!/usr/bin/env python3
"""Скриншоты продукта для документации и регрессий.

Запуск:
    QT_QPA_PLATFORM=cocoa python tools/shots.py
    # или на headless Linux:
    QT_QPA_PLATFORM=offscreen python tools/shots.py

Создаёт временную конфигурацию с демо-консолями, чтобы скриншоты
показывали продукт в осмысленном состоянии.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")
os.environ.setdefault("SENOR_CONFIG_DIR", tempfile.mkdtemp(prefix="senor-shots-"))

from PySide6.QtCore import QTimer, QUrl  # noqa: E402
from PySide6.QtGui import QGuiApplication  # noqa: E402

from senor.app import create_engine  # noqa: E402
from senor.backend.app import AppController  # noqa: E402

SHOTS = ROOT / "screenshots"

PAGES = [
    ("01-home", "home", 0),
    ("02-settings", "settings", 0),
    ("03-stream", "stream", 0),
    ("04-psn", "psn", 0),
    ("05-onboarding", "onboarding", 0),
    ("06-onboarding-step2", "onboarding", 1),
]


def main() -> int:
    app = QGuiApplication(sys.argv)
    controller = AppController()
    if controller.consoles.count == 0:
        controller.addConsole("PlayStation 5", "PS5", "192.168.1.42")
        controller.addConsole("PlayStation 4", "PS4", "192.168.1.57")
        controller.consoles.at(0).set_status("online")
        controller.consoles.at(1).set_status("standby")
        controller.selectConsole(0)
        controller.setPsnToken("demo-token-0123456789", "aWQ6MTIzNDU2Nzg5")

    engine = create_engine(controller)
    if not engine.rootObjects():
        print("QML не загрузился", file=sys.stderr)
        return 1
    window = engine.rootObjects()[0]
    SHOTS.mkdir(exist_ok=True)

    state = {"i": 0}

    def next_shot() -> None:
        if state["i"] >= len(PAGES):
            app.quit()
            return
        name, page, step = PAGES[state["i"]]
        print("shooting", name, page, flush=True)
        window.setProperty("page", page)
        window.setProperty("onboardingStep", step)
        QTimer.singleShot(450, lambda: grab(name))

    def grab(name: str) -> None:
        path = str(SHOTS / f"{name}.png")
        window.setProperty("shotPath", path)

        def check() -> None:
            if window.property("shotDone"):
                print("saved", path, flush=True)
                state["i"] += 1
                QTimer.singleShot(200, next_shot)
            else:
                QTimer.singleShot(100, check)

        QTimer.singleShot(100, check)

    QTimer.singleShot(1200, next_shot)
    # Страховка: не зависаем навсегда, если grabToImage не сработал.
    QTimer.singleShot(45000, app.quit)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
