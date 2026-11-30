"""Запуск ядра chiaki-ng и определение доступного бинарника.

Порядок поиска: переменная SENOR_CHIAKI_BIN → путь из настроек → PATH →
стандартные каталоги установки (включая macOS .app).
"""
from __future__ import annotations

import os
import plistlib
import re
import shutil
import subprocess
from pathlib import Path

from PySide6.QtCore import Property, QCoreApplication, QObject, Signal

from .consoles import Console
from .settings import Settings

PATH_CANDIDATES = ("chiaki-ng", "chiaki4deck", "chiaki")

# Минимальная поддерживаемая версия ядра.
MIN_CORE_VERSION = (1, 10, 0)
VERSION_RE = re.compile(r"(\d+)\.(\d+)(?:\.(\d+))?")


def parse_version(text: str) -> tuple[int, int, int] | None:
    match = VERSION_RE.search(text or "")
    if not match:
        return None
    return (int(match.group(1)), int(match.group(2)), int(match.group(3) or 0))


def compare_versions(current: tuple[int, int, int], minimum: tuple[int, int, int]) -> int:
    return (current > minimum) - (current < minimum)


def read_bundle_version(binary: str | Path) -> str:
    """Читает версию из macOS .app/Contents/Info.plist, если это бандл."""
    path = Path(binary).expanduser()
    for parent in path.parents:
        if parent.name == "Contents":
            info = parent / "Info.plist"
            if info.is_file():
                try:
                    with info.open("rb") as fh:
                        data = plistlib.load(fh)
                except (OSError, plistlib.InvalidFileException, ValueError):
                    return ""
                if isinstance(data, dict):
                    return str(data.get("CFBundleShortVersionString") or data.get("CFBundleVersion") or "")
            return ""
    return ""


def probe_core_version(binary: str) -> str:
    if not binary:
        return ""
    from_bundle = read_bundle_version(binary)
    if from_bundle:
        return from_bundle
    try:
        proc = subprocess.run(
            [binary, "--version"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return (proc.stdout or "") + (proc.stderr or "")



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
        self._cached_binary = None
        self._cached_version = ""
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

    @Property(str, notify=changed)
    def coreVersion(self) -> str:
        binary = self.binary
        if binary != self._cached_binary:
            self._cached_binary = binary
            self._cached_version = probe_core_version(binary) if binary else ""
        return self._cached_version

    @Property(bool, notify=changed)
    def compatible(self) -> bool:
        parsed = parse_version(self.coreVersion)
        if parsed is None:
            return True  # неизвестно — не пугаем пользователя
        return compare_versions(parsed, MIN_CORE_VERSION) >= 0

    @Property(str, notify=changed)
    def compatibilityNote(self) -> str:
        parsed = parse_version(self.coreVersion)
        if parsed is None:
            return ""
        if compare_versions(parsed, MIN_CORE_VERSION) >= 0:
            return ""
        return (
            QCoreApplication.translate("backend", 'Версия chiaki-ng %1 старше рекомендуемой %2')
            .replace("%1", self.coreVersion)
            .replace("%2", "{}.{}.{}".format(*MIN_CORE_VERSION))
        )

    def refresh(self) -> None:
        self._cached_binary = None
        self.changed.emit()

    def launch(self, console: Console | None) -> bool:
        if console is None:
            self.failed.emit(QCoreApplication.translate("backend", 'Сначала выберите консоль'))
            return False
        binary = self.binary
        if not binary:
            self.failed.emit(QCoreApplication.translate("backend", 'Ядро chiaki-ng не найдено — демонстрационный режим'))
            return False
        if not console.address:
            self.failed.emit(QCoreApplication.translate("backend", 'Укажите адрес консоли: без него chiaki-ng не запустится'))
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
            self.failed.emit(QCoreApplication.translate("backend", 'Не удалось собрать команду запуска'))
            return False
        try:
            subprocess.Popen(args, close_fds=True)
        except OSError as exc:
            self.failed.emit(QCoreApplication.translate("backend", 'Не удалось запустить chiaki-ng: %1').replace("%1", str(exc)))
            return False
        self.launched.emit(QCoreApplication.translate("backend", 'Запуск chiaki-ng для «%1»').replace("%1", console.name))
        return True
