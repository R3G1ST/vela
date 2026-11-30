"""Точка входа Vela: QML-интерфейс + backend."""
from __future__ import annotations

import os
import sys
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QTimer, Qt, QUrl
from PySide6.QtWidgets import QApplication
from PySide6.QtQml import QQmlApplicationEngine

from .version import APP_VERSION
from .backend.app import AppController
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
    engine.load(QUrl.fromLocalFile(str(UI_DIR / "VelaUI" / "Main.qml")))
    return engine


SMOKE_PAGES = ("home", "settings", "stream", "psn", "onboarding", "logs")


def run_smoke(engine) -> int:
    """Проверяет, что QML загрузился и все экраны переключаются.

    Используется в CI на macOS/Linux/Windows: `python -m vela --smoke`.
    """
    roots = engine.rootObjects()
    if not roots:
        print("SMOKE FAIL: QML не загрузился", file=sys.stderr)
        return 1
    window = roots[0]
    for page in SMOKE_PAGES:
        window.setProperty("page", page)
        QCoreApplication.processEvents()
        if window.property("page") != page:
            print(f"SMOKE FAIL: экран {page} не открылся", file=sys.stderr)
            return 1
    print("SMOKE OK:", ", ".join(SMOKE_PAGES))
    return 0


def main() -> int:
    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")
    QCoreApplication.setAttribute(Qt.AA_ShareOpenGLContexts)
    log = setup_logging()
    log.info("Vela %s: запуск", APP_VERSION)
    app = QApplication(sys.argv)
    app.setOrganizationName("Vela")
    app.setApplicationName("Vela")
    app.setApplicationVersion(APP_VERSION)

    controller = AppController()
    i18n.install(app, i18n.resolve_language(controller.settings.language))
    engine = create_engine(controller)
    if not engine.rootObjects():
        log.error("Не удалось загрузить QML-интерфейс")
        print("Не удалось загрузить QML-интерфейс", file=sys.stderr)
        return 1

    if "--psn-code" in sys.argv:
        # Резервный путь: обменять redirect-URL/код и сохранить токен.
        index = sys.argv.index("--psn-code")
        raw = sys.argv[index + 1] if len(sys.argv) > index + 1 else ""
        from .backend.psn_login import code_from_redirect, describe_error, exchange_code
        from .backend.store import save_json

        code = code_from_redirect(raw)
        if not code:
            print("PSN: не удалось найти code в строке", file=sys.stderr)
            return 2
        try:
            data = exchange_code(code, timeout=30.0)
        except Exception as exc:  # noqa: BLE001
            print("PSN: " + describe_error(exc), file=sys.stderr)
            return 1
        import time

        now = time.time()
        save_json(
            "psn.json",
            {
                "token": data["access_token"],
                "refresh_token": data.get("refresh_token", ""),
                "account_id": data["account_id"],
                "updated_at": now,
                "expires_at": now + int(data.get("expires_in") or 0),
            },
        )
        print("PSN OK: аккаунт", data["account_id"][:6] + "…")
        return 0

    if "--smoke" in sys.argv:
        return run_smoke(engine)

    if "--psn-login-smoke" in sys.argv:
        # Проверка, что встроенный браузер PSN запускается (в т.ч. в бандле).
        from .backend.psn_login import PsnLoginDialog

        dialog = PsnLoginDialog()
        QTimer.singleShot(4000, dialog._dialog.reject)
        dialog.exec()
        print("PSN LOGIN OK")
        return 0

    install_navigation(engine.rootObjects()[0], app)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
