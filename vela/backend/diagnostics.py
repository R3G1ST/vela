"""Диагностика: сведения об окружении и путях конфигурации."""
from __future__ import annotations

import json
import os
import platform
import sys
import tempfile
import zipfile
from pathlib import Path
from datetime import datetime

from PySide6 import __version__ as pyside_version
from PySide6.QtCore import QCoreApplication, Property, QObject, Signal, Slot

from .discovery import find_cli
from .store import config_dir, load_json


class Diagnostics(QObject):
    changed = Signal()

    @Property(str, notify=changed)
    def report(self) -> str:
        app = QCoreApplication.applicationName() or "vela"
        label_app = QCoreApplication.translate("backend", "Приложение")
        label_os = QCoreApplication.translate("backend", "Операционная система")
        label_cfg = QCoreApplication.translate("backend", "Каталог конфигурации")
        not_found = QCoreApplication.translate("backend", "не найден")
        return "\n".join(
            [
                f"{label_app}: {app}",
                f"Python: {platform.python_version()} ({sys.executable})",
                f"PySide6/Qt: {pyside_version}",
                f"{label_os}: {platform.system()} {platform.release()} ({platform.machine()})",
                f"{label_cfg}: {config_dir()}",
                f"chiaki-cli: {find_cli() or not_found}",
                f"VELA_CHIAKI_BIN: {os.environ.get('VELA_CHIAKI_BIN', '') or '—'}",
            ]
        )

    def refresh(self) -> None:
        self.changed.emit()

    @Slot(result=str)
    def exportArchive(self) -> str:
        """Собирает zip с логами и настройками (токены вырезаны)."""
        base = config_dir()
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        target = Path(tempfile.gettempdir()) / f"vela-diagnostics-{stamp}.zip"
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("report.txt", self.report)
            for log in sorted((base / "logs").glob("vela.log*")):
                archive.write(log, f"logs/{log.name}")
            for name in ("settings.json", "consoles.json"):
                path = base / name
                if path.exists():
                    archive.write(path, name)
            psn = base / "psn.json"
            if psn.exists():
                data = load_json("psn.json", {})
                for key in ("token", "refresh_token"):
                    if key in data:
                        data[key] = "***"
                archive.writestr("psn.json", json.dumps(data, ensure_ascii=False, indent=2))

        return str(target)
