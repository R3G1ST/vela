"""Импорт консолей из конфигурации chiaki-ng.

chiaki-ng хранит хосты в QSettings: на Linux — INI, на macOS — plist,
на Windows — реестр/INI. Здесь поддерживаются INI и plist; реестр
Windows появится отдельной задачей.
"""
from __future__ import annotations

import configparser
import os
import plistlib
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


def _registered_entry(fields: dict[str, str]) -> dict[str, Any] | None:
    nickname = (fields.get("server_nickname") or "").strip()
    if not nickname:
        return None
    return {"name": nickname, "model": "PS5", "address": "", "status": "unknown"}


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

    result: list[dict[str, Any]] = []
    for section in SECTIONS:
        for fields in _walk_plist_array(data.get(section)):
            normalized = {str(k): str(v) for k, v in fields.items()}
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
    section = data.get("settings")
    if not isinstance(section, dict):
        return {}
    return {
        "token": str(section.get("psn_auth_token", "") or ""),
        "account_id": str(section.get("psn_account_id", "") or ""),
        "refresh_token": str(section.get("psn_refresh_token", "") or ""),
    }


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
        for fields in _walk_plist_array(data.get("controller_mappings") if isinstance(data, dict) else None):
            vidpid = str(fields.get("vidpid") or "").strip()
            if vidpid:
                ids.append(vidpid)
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
