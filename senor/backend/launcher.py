"""Запуск ядра chiaki-ng и определение доступного бинарника."""
from __future__ import annotations

import os
import shutil

from PySide6.QtCore import Property, QObject, Signal

from .consoles import Console


class Launcher(QObject):
    launched = Signal(str)   # сообщение для интерфейса
    failed = Signal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._override = os.environ.get("SENOR_CHIAKI_BIN", "")

    @Property(bool, notify=launched)
    def available(self) -> bool:
        return bool(self.binary)

    @Property(str, notify=launched)
    def binary(self) -> str:
        if self._override and os.path.exists(self._override):
            return self._override
        for candidate in ("chiaki-ng", "chiaki4deck", "chiaki"):
            path = shutil.which(candidate)
            if path:
                return path
        return ""

    def launch(self, console: Console | None) -> bool:
        if console is None:
            self.failed.emit("Сначала выберите консоль")
            return False
        binary = self.binary
        if not binary:
            self.failed.emit("Ядро chiaki-ng не найдено — запущен демонстрационный стрим")
            return False
        args = [binary]
        if console.address:
            args += ["--host", console.address]
        try:
            import subprocess

            subprocess.Popen(args, close_fds=True)
        except OSError as exc:
            self.failed.emit(f"Не удалось запустить chiaki-ng: {exc}")
            return False
        self.launched.emit(f"Запуск chiaki-ng для «{console.name}»")
        return True
