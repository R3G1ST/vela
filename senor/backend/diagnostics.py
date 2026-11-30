"""Диагностика: сведения об окружении и путях конфигурации."""
from __future__ import annotations

import os
import platform
import sys

from PySide6 import __version__ as pyside_version
from PySide6.QtCore import QCoreApplication, Property, QObject, Signal

from .discovery import find_cli
from .store import config_dir


class Diagnostics(QObject):
    changed = Signal()

    @Property(str, notify=changed)
    def report(self) -> str:
        app = QCoreApplication.applicationName() or "senor"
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
                f"SENOR_CHIAKI_BIN: {os.environ.get('SENOR_CHIAKI_BIN', '') or '—'}",
            ]
        )

    def refresh(self) -> None:
        self.changed.emit()
