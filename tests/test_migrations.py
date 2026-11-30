import json

from vela.backend.settings import SETTINGS_VERSION, Settings
from vela.backend.store import config_dir


def _write(data: dict) -> None:
    (config_dir() / "settings.json").write_text(
        json.dumps(data, ensure_ascii=False), encoding="utf-8"
    )


def _read() -> dict:
    return json.loads((config_dir() / "settings.json").read_text(encoding="utf-8"))


def test_legacy_keys_are_renamed(config_dir):
    _write({"bitrateMbps": 55, "fullScreen": False, "unknown": 1})
    settings = Settings()
    assert settings.bitrate == 55
    assert settings.fullscreen is False

    saved = _read()
    assert saved["bitrate"] == 55
    assert "bitrateMbps" not in saved
    assert "fullScreen" not in saved
    assert "unknown" not in saved
    assert saved["_version"] == SETTINGS_VERSION


def test_missing_keys_get_defaults(config_dir):
    _write({"bitrate": 20})
    settings = Settings()
    assert settings.bitrate == 20
    assert settings.theme == "dark"
    assert settings.language == "system"
    assert settings.animations is True


def test_bad_values_are_coerced(config_dir):
    _write({"bitrate": "abc", "fps": 144, "theme": "neon", "language": "de", "hdr": "yes"})
    settings = Settings()
    assert settings.bitrate == 35
    assert settings.fps == 60
    assert settings.theme == "dark"
    assert settings.language == "system"
    assert settings.hdr is True


def test_future_version_is_loaded_without_downgrade(config_dir):
    _write({"_version": 99, "bitrate": 42, "theme": "light"})
    settings = Settings()
    assert settings.bitrate == 42
    assert settings.theme == "light"
    assert _read()["_version"] == 99


def test_save_writes_version(config_dir):
    Settings().save()
    assert _read()["_version"] == SETTINGS_VERSION
