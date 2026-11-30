#!/usr/bin/env python3
"""Скриншоты продукта для документации и регрессий.

Каждый кадр снимается в отдельном процессе: QML-сцена после переключения
на экран стрима не всегда отдаёт grabToImage, а отдельный процесс даёт
стабильный результат.

Запуск:
    QT_QPA_PLATFORM=cocoa python tools/shots.py
    QT_QPA_PLATFORM=offscreen python tools/shots.py   # headless Linux
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")

SHOTS = ROOT / "screenshots"

PAGES = [
    ("01-home", "home", 0, "dark"),
    ("02-settings", "settings", 0, "dark"),
    ("03-stream", "stream", 0, "dark"),
    ("04-psn", "psn", 0, "dark"),
    ("05-onboarding", "onboarding", 0, "dark"),
    ("06-onboarding-step2", "onboarding", 1, "dark"),
    ("07-logs", "logs", 0, "dark"),
    ("08-light-home", "home", 0, "light"),
    ("09-controllers", "controllers", 0, "dark"),
]


def seed_logs() -> None:
    from vela.backend.logging_setup import log_path, setup_logging

    setup_logging()
    log_path().write_text(
        "\n".join(
            [
                "2026-11-30 06:43:01,120 INFO vela.app: Vela 0.1.0: запуск",
                "2026-11-30 06:43:01,340 INFO vela.app: добавлена консоль 'PlayStation 5' (PS5, 192.168.1.42)",
                "2026-11-30 06:43:05,010 INFO vela.app: поиск консолей",
                "2026-11-30 06:43:13,502 INFO vela.app: поиск завершён: найдено=2 demo=True",
                "2026-11-30 06:44:02,887 WARNING vela.app: chiaki-cli не найден, используется демо-режим",
                "2026-11-30 06:45:11,004 ERROR vela.launcher: ядро chiaki-ng не найдено",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def render_one(name: str, page: str, step: int, theme: str = "dark") -> int:
    from PySide6.QtCore import QTimer
    from PySide6.QtGui import QGuiApplication

    from vela.app import create_engine
    from vela.backend.app import AppController

    app = QGuiApplication([sys.argv[0]])
    controller = AppController()
    controller.settings.theme = theme
    if controller.consoles.count == 0:
        controller.addConsole("PlayStation 5", "PS5", "192.168.1.42")
        controller.addConsole("PlayStation 4", "PS4", "192.168.1.57")
        controller.consoles.at(0).set_status("online")
        controller.consoles.at(1).set_status("standby")
        controller.selectConsole(0)
        controller.setPsnToken("demo-token-0123456789", "aWQ6MTIzNDU2Nzg5")
    elif controller.consoles.currentIndex < 0 and controller.consoles.count:
        controller.selectConsole(0)

    engine = create_engine(controller)
    if not engine.rootObjects():
        print("QML не загрузился", file=sys.stderr)
        return 1

    window = engine.rootObjects()[0]
    window.setProperty("page", page)
    window.setProperty("onboardingStep", step)

    path = str(SHOTS / f"{name}.png")
    result = {"done": False}

    def shoot() -> None:
        window.setProperty("shotPath", path)

    def check() -> None:
        if window.property("shotDone") or result["done"]:
            print("saved", path, flush=True)
            app.quit()
            return
        QTimer.singleShot(100, check)

    QTimer.singleShot(700, shoot)
    QTimer.singleShot(900, check)
    QTimer.singleShot(4000, app.quit)  # страховка
    app.exec()
    return 0 if os.path.exists(path) else 2


def main() -> int:
    SHOTS.mkdir(exist_ok=True)

    if "--one" in sys.argv:
        idx = sys.argv.index("--one")
        name, page, step, theme = PAGES[int(sys.argv[idx + 1])]
        return render_one(name, page, step, theme)

    config_dir = tempfile.mkdtemp(prefix="vela-shots-")
    os.environ["VELA_CONFIG_DIR"] = config_dir
    os.environ["VELA_CHIAKI_CONFIG"] = str(Path(config_dir) / "no-chiaki.conf")
    stub = Path(config_dir) / "chiaki-stub"
    stub.write_text("#!/bin/sh\necho 'chiaki-ng 1.10.1'\n")
    stub.chmod(0o755)
    os.environ["VELA_CHIAKI_BIN"] = str(stub)
    seed_logs()

    failed = []
    for index, (name, page, step, theme) in enumerate(PAGES):
        print("shooting", name, page, flush=True)
        env = dict(os.environ)
        env["VELA_CONFIG_DIR"] = config_dir
        env["VELA_CHIAKI_CONFIG"] = os.environ["VELA_CHIAKI_CONFIG"]
        env["VELA_CHIAKI_BIN"] = os.environ["VELA_CHIAKI_BIN"]
        code = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--one", str(index)],
            env=env,
            check=False,
        ).returncode
        if code != 0:
            failed.append(name)
        time.sleep(0.15)

    if failed:
        print("не удалось снять:", ", ".join(failed), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
