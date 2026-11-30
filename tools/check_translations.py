#!/usr/bin/env python3
"""Проверка каталога переводов: пустые строки, плейсхолдеры, длина."""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TS = ROOT / "senor" / "translations" / "senor_en.ts"

PLACEHOLDER = re.compile(r"%\d")
MAX_RATIO = 1.6
LONG_SOURCE = 24


def placeholders(text: str) -> set[str]:
    return set(PLACEHOLDER.findall(text or ""))


def validate(path: Path = TS) -> tuple[list[str], list[str]]:
    """Возвращает (ошибки, предупреждения)."""
    tree = ET.parse(path)
    errors: list[str] = []
    warnings: list[str] = []
    for ctx in tree.getroot().findall("context"):
        name = ctx.findtext("name") or "?"
        for msg in ctx.findall("message"):
            src = msg.findtext("source") or ""
            tr = msg.findtext("translation") or ""
            if not tr.strip():
                errors.append(f"[{name}] пустой перевод: {src!r}")
                continue
            if placeholders(src) != placeholders(tr):
                errors.append(
                    f"[{name}] несовпадение плейсхолдеров: {src!r} -> {tr!r}"
                )
            if len(src) >= LONG_SOURCE and len(tr) > len(src) * MAX_RATIO:
                warnings.append(
                    f"[{name}] длинный перевод ({len(tr)} vs {len(src)}): {tr!r}"
                )
    return errors, warnings


def main() -> int:
    if not TS.exists():
        print(f"каталог не найден: {TS}", file=sys.stderr)
        return 2
    errors, warnings = validate()
    for warning in warnings:
        print("warning:", warning)
    for error in errors:
        print("error:", error)
    if errors:
        print(f"ошибок: {len(errors)}")
        return 1
    print(f"ok: каталог корректен, предупреждений: {len(warnings)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
