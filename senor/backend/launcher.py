"""Запуск ядра chiaki-ng и определение доступного бинарника.

Порядок поиска: переменная SENOR_CHIAKI_BIN → путь из настроек → PATH →
стандартные каталоги установки (включая macOS .app).
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from PySide6.QtCore import Property, QObject, Signal

from .consoles import Console
from .settings import Settings

PATH_CANDIDATES = ("chiaki-ng", "chiaki4deck", "chiaki")


def bundle_candidates() -> list[Path]:
    home = Path.home()
    return [
        Path("/Applications/chiaki-ng.app/Contents/MacOS/chiaki-ng"),
        home / "Applications/chiaki-ng.app/Contents/MacOS/chiaki-ng",
        Path("/usr/local/bin/chiaki-ng"),
        Path("/opt/homebrew/bin/chiaki-ng"),
        Path("C:/Program Files/chiaki-ng/chiaki-ng.exe"),
        Path("C:/Program Files (x86)/chiaki-ng/chiaki-ng.exe"),
    ]


def _is_executable_file(path: str | Path) -> bool:
    p = Path(path).expanduser()
    return p.is_file() and os.access(p, os.X_OK)


def build_stream_args(
    binary: str,
    name: str,
    address: str,
    profile: str = "",
    fullscreen: bool = False,
    opengl: bool = False,
) -> list[str] | None:
    """Собирает команду `chiaki stream`, совместимую с chiaki-ng.

    Возвращает None, если не хватает адреса: без него CLI не запустится.
    """
    name = (name or "").strip()
    address = (address or "").strip()
    if not binary or not name or not address:
        return None
    args = [binary, "stream", name, address]
    if profile:
        args += ["--profile", profile]
    if fullscreen:
        args.append("--fullscreen")
    if opengl:
        args.append("--opengl")
    return args


def resolve_binary(env_value: str, custom: str, which=shutil.which,
                   exists=_is_executable_file, bundles=None) -> str:
    if env_value and exists(env_value):
        return str(Path(env_value).expanduser())
    if custom and exists(custom):
        return str(Path(custom).expanduser())
    for candidate in PATH_CANDIDATES:
        found = which(candidate)
        if found:
            return found
    for path in (bundles if bundles is not None else bundle_candidates()):
        if exists(path):
            return str(path)
    return ""


class Launcher(QObject):
    launched = Signal(str)
    failed = Signal(str)
    changed = Signal()

    def __init__(self, settings: Settings | None = None, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._settings = settings
        if settings is not None:
            settings.changed.connect(
                lambda key: self.changed.emit() if key == "binaryPath" else None
            )

    @Property(bool, notify=changed)
    def available(self) -> bool:
        return bool(self.binary)

    @Property(str, notify=changed)
    def binary(self) -> str:
        custom = self._settings.binaryPath if self._settings is not None else ""
        return resolve_binary(os.environ.get("SENOR_CHIAKI_BIN", ""), custom)

    def refresh(self) -> None:
        self.changed.emit()

    def launch(self, console: Console | None) -> bool:
        if console is None:
            self.failed.emit("Сначала выберите консоль")
            return False
        binary = self.binary
        if not binary:
            self.failed.emit("Ядро chiaki-ng не найдено — демонстрационный режим")
            return False
        if not console.address:
            self.failed.emit("Укажите адрес консоли: без него chiaki-ng не запустится")
            return False
        args = build_stream_args(
            binary,
            console.name,
            console.address,
            profile=self._settings.streamProfile if self._settings else "",
            fullscreen=bool(self._settings.fullscreen) if self._settings else False,
            opengl=(self._settings.renderer == "opengl") if self._settings else False,
        )
        if args is None:
            self.failed.emit("Не удалось собрать команду запуска")
            return False
        try:
            subprocess.Popen(args, close_fds=True)
        except OSError as exc:
            self.failed.emit(f"Не удалось запустить chiaki-ng: {exc}")
            return False
        self.launched.emit(f"Запуск chiaki-ng для «{console.name}»")
        return True
