"""Настройки приложения с сохранением в JSON."""
from __future__ import annotations

from typing import Any

from PySide6.QtCore import Property, QObject, Signal

from .store import load_json, save_json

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
    "language": "system",
    "theme": "dark",
    "animations": True,
}


class Settings(QObject):
    changed = Signal(str)  # имя изменённого ключа
    saved = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        stored = load_json("settings.json", {})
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
        save_json("settings.json", data)
        self.saved.emit()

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

    @Property(bool, notify=changed)
    def mic(self) -> bool:
        return bool(self._values["mic"])

    @mic.setter
    def mic(self, value: bool) -> None:
        self.set("mic", bool(value))
