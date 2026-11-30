"""Запуск ядра chiaki-ng и определение доступного бинарника.

Порядок поиска: переменная VELA_CHIAKI_BIN → путь из настроек → PATH →
стандартные каталоги установки (включая macOS .app).
"""
from __future__ import annotations

import logging
import os
import plistlib
import re
import shutil
import subprocess
import sys
import threading
from pathlib import Path

from PySide6.QtCore import Property, QCoreApplication, QObject, Signal

from .consoles import Console
from .settings import Settings

PATH_CANDIDATES = ("chiaki-ng", "chiaki4deck", "chiaki")

# Минимальная поддерживаемая версия ядра.
MIN_CORE_VERSION = (1, 10, 0)
VERSION_RE = re.compile(r"(\d+)\.(\d+)(?:\.(\d+))?")

# Переменные окружения, которые PyInstaller/наше Qt-приложение выставляют для
# себя. Дочерний chiaki-ng — отдельная сборка Qt, и унаследованные пути к
# плагинам Vela ломают его платформенный плагин и QML (SIGSEGV/SIGABRT сразу
# после открытия окна). Поэтому перед запуском ядра их нужно убрать.
CHILD_ENV_DROP = (
    "QT_PLUGIN_PATH",
    "QT_QPA_PLATFORM_PLUGIN_PATH",
    "QT_QPA_PLATFORM",
    "QT_QUICK_CONTROLS_STYLE",
    "QML2_IMPORT_PATH",
    "QML_IMPORT_PATH",
    "QML_DISABLE_DISK_CACHE",
    "DYLD_LIBRARY_PATH",
    "DYLD_FRAMEWORK_PATH",
    "DYLD_INSERT_LIBRARIES",
    "LD_LIBRARY_PATH",
    "PYTHONHOME",
    "PYTHONPATH",
    "PYTHONEXECUTABLE",
    "__PYVENV_LAUNCHER__",
)


def stream_env(base: dict[str, str] | None = None) -> dict[str, str]:
    """Окружение для дочернего ядра без следов PyInstaller и Qt Vela."""
    env = dict(os.environ if base is None else base)
    for key in CHILD_ENV_DROP:
        env.pop(key, None)
    return env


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



def bundled_core_candidates() -> list[Path]:
    """Пути к chiaki-ng, вшитому внутрь Vela.app."""
    result: list[Path] = []
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        # В onedir-бандле _MEIPASS = Contents/Frameworks.
        result.append(Path(meipass).parent / "Resources/chiaki-ng.app/Contents/MacOS/chiaki")
    exe = Path(sys.executable).resolve()
    result.append(exe.parent.parent / "Resources/chiaki-ng.app/Contents/MacOS/chiaki")
    return result


def bundle_candidates() -> list[Path]:
    home = Path.home()
    result: list[Path] = []
    for base in (Path("/Applications"), home / "Applications"):
        for bundle in ("chiaki-ng.app", "Chiaki.app", "chiaki4deck.app"):
            for exe in ("chiaki", "chiaki-ng", "chiaki4deck"):
                result.append(base / bundle / "Contents/MacOS" / exe)
    result += [
        Path("/usr/local/bin/chiaki-ng"),
        Path("/opt/homebrew/bin/chiaki-ng"),
        Path("/usr/local/bin/chiaki"),
        Path("/opt/homebrew/bin/chiaki"),
        Path("C:/Program Files/chiaki-ng/chiaki-ng.exe"),
        Path("C:/Program Files (x86)/chiaki-ng/chiaki-ng.exe"),
    ]
    return result


def _is_executable_file(path: str | Path) -> bool:
    p = Path(path).expanduser()
    return p.is_file() and os.access(p, os.X_OK)


def build_stream_args(
    binary: str,
    name: str,
    address: str,
    profile: str = "",
    fullscreen: bool = False,
    zoom: bool = False,
    stretch: bool = False,
    opengl: bool = False,
    exit_on_stream_exit: bool = False,
) -> list[str] | None:
    """Собирает команду `chiaki stream`, совместимую с chiaki-ng.

    Возвращает None, если не хватает адреса: без него CLI не запустится.
    """
    name = (name or "").strip()
    address = (address or "").strip()
    if not binary or not name or not address:
        return None
    # chiaki-ng разбирает опции только до позиционных аргументов,
    # поэтому --profile/--fullscreen идут первыми.
    args = [binary]
    if profile:
        args += ["--profile", profile]
    if fullscreen:
        args.append("--fullscreen")
    if zoom:
        args.append("--zoom")
    if stretch:
        args.append("--stretch")
    if opengl:
        args.append("--opengl")
    if exit_on_stream_exit:
        args.append("--exit-app-on-stream-exit")
    args += ["stream", name, address]
    return args


def app_bundle_for(binary: str | Path) -> Path | None:
    """Возвращает .app-бандл, внутри которого лежит бинарник, если он есть."""
    path = Path(binary).expanduser()
    for parent in path.parents:
        if parent.suffix == ".app":
            return parent
    return None


def open_launch_command(binary: str, args: list[str]) -> list[str] | None:
    """Команда запуска через LaunchServices (`open`), а не прямым exec.

    Прямой запуск бинарника из вложенного .app на macOS лишает процесс
    полноценной идентичности приложения: chiaki-ng открывается обычным окном
    с заголовком вместо полноэкранного режима (и картинка выходит
    растянутой/обрезанной). `open` запускает бандл так же, как Finder.
    """
    if sys.platform != "darwin":
        return None
    bundle = app_bundle_for(binary)
    if bundle is None:
        return None
    return ["/usr/bin/open", "-n", "-W", "-a", str(bundle), "--args", *args]


def resolve_binary(env_value: str, custom: str, which=shutil.which,
                   exists=_is_executable_file, bundles=None, bundled=None) -> str:
    if env_value and exists(env_value):
        return str(Path(env_value).expanduser())
    if custom and exists(custom):
        return str(Path(custom).expanduser())
    for path in (bundled or []):
        if exists(path):
            return str(path)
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
    streamFinished = Signal(int)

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
        return resolve_binary(
            os.environ.get("VELA_CHIAKI_BIN", ""),
            custom,
            bundled=bundled_core_candidates(),
        )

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
        current = getattr(self, "_process", None)
        if current is not None and current.poll() is None:
            # Защита от двойного клика: второй экземпляр ядра не нужен.
            return True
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
        stream_name = getattr(console, "streamName", None) or console.name
        args = build_stream_args(
            binary,
            stream_name,
            console.address,
            profile=self._settings.streamProfile if self._settings else "",
            fullscreen=self._settings.windowMode == "fullscreen" if self._settings else False,
            zoom=self._settings.windowMode == "zoom" if self._settings else False,
            stretch=self._settings.windowMode == "stretch" if self._settings else False,
            opengl=(self._settings.renderer == "opengl") if self._settings else False,
            exit_on_stream_exit=True,
        )
        if args is None:
            self.failed.emit(QCoreApplication.translate("backend", 'Не удалось собрать команду запуска'))
            return False
        try:
            from .chiaki_import import set_hw_decoder

            if self._settings is not None:
                set_hw_decoder(self._settings.hwDecoder)
        except Exception:  # noqa: BLE001
            pass
        open_cmd = open_launch_command(binary, args[1:])
        try:
            if open_cmd is not None:
                proc = subprocess.Popen(
                    open_cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    text=True,
                    close_fds=True,
                    env=stream_env(),
                )
            else:
                proc = subprocess.Popen(
                    args,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    close_fds=True,
                    env=stream_env(),
                )
        except OSError as exc:
            self.failed.emit(QCoreApplication.translate("backend", 'Не удалось запустить chiaki-ng: %1').replace("%1", str(exc)))
            return False
        self.launched.emit(QCoreApplication.translate("backend", 'Запуск chiaki-ng для «%1»').replace("%1", stream_name))
        self._process = proc
        self._monitor_thread = threading.Thread(target=self._watch, args=(proc,), daemon=True)
        self._monitor_thread.start()
        threading.Thread(target=self._wait_stream, args=(proc,), daemon=True).start()
        return True

    def _wait_stream(self, proc: subprocess.Popen) -> None:
        code = proc.wait()
        if getattr(self, "_process", None) is proc:
            self._process = None
        self.streamFinished.emit(code)

    def _watch(self, proc: subprocess.Popen) -> None:
        """Ловит быстрый выход с ошибкой (например, консоль не зарегистрирована)."""
        try:
            out, err = proc.communicate(timeout=3.0)
        except subprocess.TimeoutExpired:
            return
        if proc.returncode != 0:
            lines = (err or out or "").strip().splitlines()
            logging.getLogger("vela.launcher").warning(
                "chiaki завершился с кодом %s: %s", proc.returncode, (lines[-1] if lines else "")
            )
            text = lines[-1] if lines else f"chiaki-ng завершился с кодом {proc.returncode}"
            if "No configuration found" in text:
                text = QCoreApplication.translate(
                    "backend",
                    "Консоль не зарегистрирована в chiaki-ng. Зарегистрируйте её в chiaki-ng и укажите то же имя в Vela (поле «Имя в chiaki-ng»).",
                )
            self.failed.emit(text[:300])

    def wait(self, timeout: float = 3.0) -> None:
        thread = getattr(self, "_monitor_thread", None)
        if thread is not None:
            thread.join(timeout)
