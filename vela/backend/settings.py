"""Настройки приложения с сохранением в JSON."""
from __future__ import annotations

from typing import Any

from PySide6.QtCore import Property, QObject, Signal, Slot

from .store import config_dir, load_json, save_json

SETTINGS_VERSION = 2

# Переименования ключей между версиями.
LEGACY_KEYS = {
    "bitrateMbps": "bitrate",
    "fullScreen": "fullscreen",
}

ALLOWED = {
    "theme": {"dark", "light", "oled"},
    "language": {"system", "ru", "en"},
    "renderer": {"vulkan", "opengl", "auto"},
    "preset": {"quality", "balanced", "latency"},
    "windowMode": {"windowed", "fullscreen", "zoom", "stretch"},
    "hwDecoder": {"none", "auto", "videotoolbox"},
}

DEFAULTS: dict[str, Any] = {
    "preset": "balanced",
    "bitrate": 35,
    "resolution": "1920x1080",
    "fps": 60,
    "hdr": True,
    "zeroCopy": True,
    "renderer": "vulkan",
    "vsync": False,
    "showStats": True,
    "hideCursor": True,
    "mic": False,
    "rememberWindow": True,
    "binaryPath": "",
    "streamProfile": "",
    "fullscreen": True,
    "windowMode": "fullscreen",
    "hwDecoder": "none",
    "language": "system",
    "theme": "dark",
    "animations": True,
    "lastConsole": "",
}


DEFAULT_PROFILE = "default"
PROFILES_DIR = "profiles"


def _profile_file(name: str) -> str:
    if name == DEFAULT_PROFILE:
        return "settings.json"
    safe = "".join(ch for ch in name if ch.isalnum() or ch in ("-", "_")) or "profile"
    return f"{PROFILES_DIR}/{safe}.json"


class Settings(QObject):
    changed = Signal(str)  # имя изменённого ключа
    saved = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        state = load_json("profiles.json", {})
        current = state.get("current", DEFAULT_PROFILE) if isinstance(state, dict) else DEFAULT_PROFILE
        if current != DEFAULT_PROFILE and not (config_dir() / _profile_file(current)).exists():
            current = DEFAULT_PROFILE
        self._current_profile = current

        stored = load_json(_profile_file(current), {})
        raw = dict(stored) if isinstance(stored, dict) else {}
        migrated = self._migrate(raw)

        self._values = dict(DEFAULTS)
        for key, value in migrated.items():
            if key in DEFAULTS:
                self._values[key] = self._coerce(key, value)

        if migrated != raw:
            self.save()

    @staticmethod
    def _migrate(raw: dict[str, Any]) -> dict[str, Any]:
        data = dict(raw)
        for old, new in LEGACY_KEYS.items():
            if old in data:
                if new not in data:
                    data[new] = data[old]
                data.pop(old, None)
        version = data.get("_version", 1)
        try:
            version = int(version)
        except (TypeError, ValueError):
            version = 1
        if version < SETTINGS_VERSION:
            data["_version"] = SETTINGS_VERSION
        return data

    @staticmethod
    def _coerce(key: str, value: Any) -> Any:
        default = DEFAULTS[key]
        try:
            if isinstance(default, bool):
                return bool(value)
            if isinstance(default, int):
                number = int(value)
                if key == "bitrate":
                    return max(5, min(100, number))
                if key == "fps":
                    return 30 if number == 30 else 60
                return number
            if isinstance(default, str):
                text = str(value)
                if key in ALLOWED and text not in ALLOWED[key]:
                    return default
                return text
        except (TypeError, ValueError):
            return default
        return value

    # --- общий доступ ----------------------------------------------------
    def get(self, key: str) -> Any:
        return self._values.get(key, DEFAULTS.get(key))

    def set(self, key: str, value: Any) -> None:
        if key not in DEFAULTS:
            return
        if self._values.get(key) == value:
            return
        self._values[key] = value
        self.changed.emit(key)
        self.save()

    def save(self) -> None:
        data = dict(self._values)
        data["_version"] = SETTINGS_VERSION
        save_json(_profile_file(self._current_profile), data)
        save_json("profiles.json", {"current": self._current_profile})
        self.saved.emit()

    @Property("QVariantList", notify=changed)
    def profiles(self) -> list[str]:
        names = [DEFAULT_PROFILE]
        folder = config_dir() / PROFILES_DIR
        if folder.is_dir():
            for path in sorted(folder.glob("*.json")):
                if path.stem not in names:
                    names.append(path.stem)
        return names

    @Property(str, notify=changed)
    def currentProfile(self) -> str:
        return self._current_profile

    @Slot(str)
    def switchProfile(self, name: str) -> None:
        if not name or name == self._current_profile:
            return
        if name not in self.profiles:
            return
        self.save()
        self._current_profile = name
        self._reload()
        self.save()
        self.changed.emit("profile")

    @Slot(str, result=bool)
    def createProfile(self, name: str) -> bool:
        name = (name or "").strip()
        if not name or name in self.profiles:
            return False
        self.save()
        save_json(_profile_file(name), {**self._values, "_version": SETTINGS_VERSION})
        self._current_profile = name
        save_json("profiles.json", {"current": name})
        self.changed.emit("profile")
        return True

    def _reload(self) -> None:
        stored = load_json(_profile_file(self._current_profile), {})
        raw = dict(stored) if isinstance(stored, dict) else {}
        migrated = self._migrate(raw)
        self._values = dict(DEFAULTS)
        for key, value in migrated.items():
            if key in DEFAULTS:
                self._values[key] = self._coerce(key, value)

    def reset(self) -> None:
        self._values = dict(DEFAULTS)
        self.save()
        self.changed.emit("reset")

    def as_dict(self) -> dict[str, Any]:
        return dict(self._values)

    # --- свойства --------------------------------------------------------
    @Property(str, notify=changed)
    def preset(self) -> str:
        return self._values["preset"]

    @preset.setter
    def preset(self, value: str) -> None:
        self.set("preset", value)

    @Property(int, notify=changed)
    def bitrate(self) -> int:
        return int(self._values["bitrate"])

    @bitrate.setter
    def bitrate(self, value: int) -> None:
        self.set("bitrate", max(5, min(100, int(value))))

    @Property(str, notify=changed)
    def resolution(self) -> str:
        return self._values["resolution"]

    @resolution.setter
    def resolution(self, value: str) -> None:
        self.set("resolution", value)

    @Property(int, notify=changed)
    def fps(self) -> int:
        return int(self._values["fps"])

    @fps.setter
    def fps(self, value: int) -> None:
        self.set("fps", 30 if int(value) == 30 else 60)

    @Property(bool, notify=changed)
    def hdr(self) -> bool:
        return bool(self._values["hdr"])

    @hdr.setter
    def hdr(self, value: bool) -> None:
        self.set("hdr", bool(value))

    @Property(bool, notify=changed)
    def zeroCopy(self) -> bool:
        return bool(self._values["zeroCopy"])

    @zeroCopy.setter
    def zeroCopy(self, value: bool) -> None:
        self.set("zeroCopy", bool(value))

    @Property(str, notify=changed)
    def renderer(self) -> str:
        return self._values["renderer"]

    @renderer.setter
    def renderer(self, value: str) -> None:
        self.set("renderer", value)

    @Property(bool, notify=changed)
    def vsync(self) -> bool:
        return bool(self._values["vsync"])

    @vsync.setter
    def vsync(self, value: bool) -> None:
        self.set("vsync", bool(value))

    @Property(bool, notify=changed)
    def showStats(self) -> bool:
        return bool(self._values["showStats"])

    @showStats.setter
    def showStats(self, value: bool) -> None:
        self.set("showStats", bool(value))

    @Property(bool, notify=changed)
    def hideCursor(self) -> bool:
        return bool(self._values["hideCursor"])

    @hideCursor.setter
    def hideCursor(self, value: bool) -> None:
        self.set("hideCursor", bool(value))

    @Property(str, notify=changed)
    def binaryPath(self) -> str:
        return self._values["binaryPath"]

    @binaryPath.setter
    def binaryPath(self, value: str) -> None:
        self.set("binaryPath", value.strip())

    @Property(str, notify=changed)
    def streamProfile(self) -> str:
        return self._values["streamProfile"]

    @streamProfile.setter
    def streamProfile(self, value: str) -> None:
        self.set("streamProfile", value.strip())

    @Property(str, notify=changed)
    def windowMode(self) -> str:
        return self._values["windowMode"]

    @windowMode.setter
    def windowMode(self, value: str) -> None:
        self.set("windowMode", value if value in ALLOWED["windowMode"] else "fullscreen")

    @Property(str, notify=changed)
    def hwDecoder(self) -> str:
        return self._values["hwDecoder"]

    @hwDecoder.setter
    def hwDecoder(self, value: str) -> None:
        self.set("hwDecoder", value if value in ALLOWED["hwDecoder"] else "none")

    @Property(bool, notify=changed)
    def fullscreen(self) -> bool:
        return bool(self._values["fullscreen"])

    @fullscreen.setter
    def fullscreen(self, value: bool) -> None:
        self.set("fullscreen", bool(value))

    @Property(str, notify=changed)
    def language(self) -> str:
        return self._values["language"]

    @language.setter
    def language(self, value: str) -> None:
        self.set("language", value if value in ("system", "ru", "en") else "system")

    @Property(str, notify=changed)
    def theme(self) -> str:
        return self._values["theme"]

    @theme.setter
    def theme(self, value: str) -> None:
        self.set("theme", value if value in ("dark", "light", "oled") else "dark")

    @Property(bool, notify=changed)
    def animations(self) -> bool:
        return bool(self._values["animations"])

    @animations.setter
    def animations(self, value: bool) -> None:
        self.set("animations", bool(value))

    @Property(str, notify=changed)
    def lastConsole(self) -> str:
        return self._values["lastConsole"]

    @lastConsole.setter
    def lastConsole(self, value: str) -> None:
        self.set("lastConsole", str(value))

    @Property(bool, notify=changed)
    def mic(self) -> bool:
        return bool(self._values["mic"])

    @mic.setter
    def mic(self, value: bool) -> None:
        self.set("mic", bool(value))
