"""Импорт консолей из конфигурации chiaki-ng.

chiaki-ng хранит хосты в QSettings: на Linux — INI, на macOS — plist,
на Windows — реестр/INI. Здесь поддерживаются INI и plist; реестр
Windows появится отдельной задачей.
"""
from __future__ import annotations

import configparser
import os
import plistlib
import subprocess
import sys
from pathlib import Path
from typing import Any

SECTIONS = ("manual_hosts", "registered_hosts")


def candidates() -> list[Path]:
    home = Path.home()
    paths = [
        home / ".config/Chiaki/Chiaki.conf",
        home / ".config/chiaki/chiaki.conf",
        home / ".config/Chiaki/chiaki.conf",
        home / "Library/Preferences/com.chiaki.Chiaki.plist",
        home / "Library/Preferences/com.Chiaki.Chiaki.plist",
        home / "Library/Preferences/Chiaki.Chiaki.plist",
    ]
    appdata = os.environ.get("APPDATA")
    if appdata:
        paths.append(Path(appdata) / "Chiaki" / "Chiaki.ini")
    return paths


def find_config() -> Path | None:
    override = os.environ.get("VELA_CHIAKI_CONFIG")
    if override:
        path = Path(override).expanduser()
        return path if path.is_file() else None
    for path in candidates():
        if path.is_file():
            return path
    return None


def _manual_entry(fields: dict[str, str]) -> dict[str, Any] | None:
    address = (fields.get("host") or "").strip()
    if not address:
        return None
    nickname = (fields.get("nickname") or "").strip()
    return {
        "name": nickname or f"PlayStation ({address})",
        "model": "PS5",
        "address": address,
        "status": "unknown",
    }


def _regist_key(value: Any) -> str:
    if not isinstance(value, (bytes, bytearray)):
        return str(value or "").strip()
    raw = bytes(value).split(b"\x00", 1)[0]
    return raw.decode("ascii", errors="ignore").strip()


def _normalize_mac(value: Any) -> str:
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).hex().lower()
    return str(value or "").replace(":", "").replace("-", "").strip().lower()


def _registered_entry(fields: dict[str, Any]) -> dict[str, Any] | None:
    nickname = (fields.get("server_nickname") or "").strip()
    if not nickname:
        return None
    return {
        "name": nickname,
        "model": "PS5",
        "address": "",
        "status": "unknown",
        "mac": _normalize_mac(fields.get("server_mac")),
        "regist_key": _regist_key(fields.get("rp_regist_key")),
    }


def parse_ini(path: Path) -> list[dict[str, Any]]:
    parser = configparser.RawConfigParser(strict=False)
    try:
        parser.read(path, encoding="utf-8")
    except (OSError, configparser.Error):
        return []

    result: list[dict[str, Any]] = []
    for section in SECTIONS:
        if not parser.has_section(section):
            continue
        entries: dict[str, dict[str, str]] = {}
        for key, value in parser.items(section):
            if "\\" not in key:
                continue
            index, field = key.split("\\", 1)
            entries.setdefault(index, {})[field] = str(value)
        for fields in entries.values():
            entry = _manual_entry(fields) if section == "manual_hosts" else _registered_entry(fields)
            if entry:
                result.append(entry)
    return result


def _flatten(data: dict[str, Any], prefix: str = ""):
    for key, value in data.items():
        name = f"{prefix}{key}"
        if isinstance(value, dict):
            yield from _flatten(value, name + ".")
        else:
            yield name, value


def _walk_plist_array(node: Any) -> list[dict[str, str]]:
    """QSettings в plist может хранить массив как список или как словарь 1..N."""
    if isinstance(node, list):
        return [item for item in node if isinstance(item, dict)]
    if isinstance(node, dict):
        items = []
        for value in node.values():
            if isinstance(value, dict):
                items.append(value)
        return items
    return []


def parse_plist(path: Path) -> list[dict[str, Any]]:
    try:
        with path.open("rb") as fh:
            data = plistlib.load(fh)
    except (OSError, plistlib.InvalidFileException, ValueError):
        return []
    if not isinstance(data, dict):
        return []

    # macOS QSettings пишет плоские ключи: registered_hosts.1.server_nickname.
    grouped: dict[tuple[str, str], dict[str, Any]] = {}
    for key, value in _flatten(data):
        parts = key.split(".")
        if len(parts) >= 3 and parts[0] in SECTIONS:
            grouped.setdefault((parts[0], parts[1]), {})[parts[2]] = value
        elif len(parts) >= 4 and parts[1] in SECTIONS:
            grouped.setdefault((parts[1], parts[2]), {})[parts[3]] = value

    # На случай вложенного plist (некоторые версии QSettings).
    for section in SECTIONS:
        for fields in _walk_plist_array(data.get(section)):
            grouped.setdefault((section, str(len(grouped))), {}).update(fields)

    result: list[dict[str, Any]] = []
    for (section, _index), fields in grouped.items():
        normalized = {
            str(k): (v if isinstance(v, (bytes, bytearray)) else str(v))
            for k, v in fields.items()
        }
        entry = _manual_entry(normalized) if section == "manual_hosts" else _registered_entry(normalized)
        if entry:
            result.append(entry)
    return result


def parse_file(path: Path) -> list[dict[str, Any]]:
    if path.suffix.lower() == ".plist" or sys.platform == "darwin" and path.suffix == "":
        return parse_plist(path)
    return parse_ini(path)


def parse_psn_ini(path: Path) -> dict[str, str]:
    parser = configparser.RawConfigParser(strict=False)
    try:
        parser.read(path, encoding="utf-8")
    except (OSError, configparser.Error):
        return {}
    if not parser.has_section("settings"):
        return {}
    return {
        "token": parser.get("settings", "psn_auth_token", fallback=""),
        "account_id": parser.get("settings", "psn_account_id", fallback=""),
        "refresh_token": parser.get("settings", "psn_refresh_token", fallback=""),
    }


def parse_psn_plist(path: Path) -> dict[str, str]:
    try:
        with path.open("rb") as fh:
            data = plistlib.load(fh)
    except (OSError, plistlib.InvalidFileException, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    values: dict[str, str] = {}
    for key, value in _flatten(data):
        if key.startswith("settings."):
            values[key.split(".", 1)[1]] = str(value or "")
    return {
        "token": values.get("psn_auth_token", ""),
        "account_id": values.get("psn_account_id", ""),
        "refresh_token": values.get("psn_refresh_token", ""),
    }


# Значения настройки Vela → значения, которые понимает ядро.
# Пустая строка означает «только программное декодирование»:
# ffmpegdecoder получает hw_decoder_name = NULL.
CORE_HW_DECODER = {"none": "", "auto": "auto", "videotoolbox": "videotoolbox"}


def core_hw_decoder(value: str) -> str:
    return CORE_HW_DECODER.get(value, "")


def _write_pref_file(path: Path, value: str) -> bool:
    """Прямая запись в plist/INI — запасной путь (Linux, тесты, ошибки defaults)."""
    try:
        if path.suffix.lower() == ".plist":
            with path.open("rb") as fh:
                data = plistlib.load(fh)
            if not isinstance(data, dict):
                return False
            data["settings.hw_decoder"] = value
            path.write_bytes(plistlib.dumps(data))
            return True
        parser = configparser.RawConfigParser(strict=False)
        parser.read(path, encoding="utf-8")
        if not parser.has_section("settings"):
            parser.add_section("settings")
        parser.set("settings", "hw_decoder", value)
        with path.open("w", encoding="utf-8") as fh:
            parser.write(fh)
        return True
    except (OSError, ValueError, configparser.Error):
        return False


def _write_macos_pref(path: Path, value: str) -> bool:
    """Пишет через `defaults`, чтобы значение попало в кэш cfprefsd.

    Прямая правка plist-файла ненадёжна: cfprefsd держит копию в памяти и
    может перезаписать файл старыми значениями до запуска ядра.
    """
    if sys.platform != "darwin" or path.suffix.lower() != ".plist":
        return False
    domain = path.stem
    try:
        proc = subprocess.run(
            ["/usr/bin/defaults", "write", domain, "settings.hw_decoder", "-string", value],
            capture_output=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    if proc.returncode != 0:
        return False
    check = subprocess.run(
        ["/usr/bin/defaults", "read-type", domain, "settings.hw_decoder"],
        capture_output=True,
        timeout=5,
        check=False,
    )
    return check.returncode == 0


def set_hw_decoder(value: str) -> bool:
    """Пишет настройку декодера в конфигурацию ядра (plist/INI)."""
    path = find_config()
    if path is None:
        return False
    core_value = core_hw_decoder(value)
    if os.environ.get("VELA_CHIAKI_CONFIG"):
        return _write_pref_file(path, core_value)
    if _write_macos_pref(path, core_value):
        return True
    return _write_pref_file(path, core_value)


def load_controller_ids() -> tuple[list[str], Path | None]:
    """Возвращает VID:PID контроллеров с сохранённой раскладкой."""
    path = find_config()
    if path is None:
        return [], None
    ids: list[str] = []
    if path.suffix.lower() == ".plist":
        try:
            with path.open("rb") as fh:
                data = plistlib.load(fh)
        except (OSError, plistlib.InvalidFileException, ValueError):
            return [], path
        for key, value in _flatten(data if isinstance(data, dict) else {}):
            if key.startswith("controller_mappings.") and key.endswith(".vidpid"):
                if str(value).strip():
                    ids.append(str(value).strip())
        return ids, path

    parser = configparser.RawConfigParser(strict=False)
    try:
        parser.read(path, encoding="utf-8")
    except (OSError, configparser.Error):
        return [], path
    if parser.has_section("controller_mappings"):
        collected: dict[str, str] = {}
        for key, value in parser.items("controller_mappings"):
            if "\\" not in key:
                continue
            index, field = key.split("\\", 1)
            if field == "vidpid":
                collected[index] = str(value).strip()
        ids = [value for value in collected.values() if value]
    return ids, path


def load_psn() -> tuple[dict[str, str], Path | None]:
    path = find_config()
    if path is None:
        return {}, None
    if path.suffix.lower() == ".plist":
        return parse_psn_plist(path), path
    return parse_psn_ini(path), path


def load_hosts() -> tuple[list[dict[str, Any]], Path | None]:
    path = find_config()
    if path is None:
        return [], None
    return parse_file(path), path
