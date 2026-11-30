#!/usr/bin/env python3
"""Генерирует JSON тела GitHub Release из шаблона и CHANGELOG.

    python tools/release_body.py 1.0.3 > /tmp/body.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "docs" / "RELEASE-NOTES-TEMPLATE.md"
CHANGELOG = ROOT / "CHANGELOG.md"


def changelog_section(version: str) -> str:
    text = CHANGELOG.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"^## \[{re.escape(version)}\].*?$(.*?)(?=^## \[|\Z)", re.MULTILINE | re.DOTALL
    )
    match = pattern.search(text)
    return match.group(1).strip() if match else ""


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: release_body.py <version>", file=sys.stderr)
        return 2
    version = sys.argv[1].lstrip("v")
    body = TEMPLATE.read_text(encoding="utf-8")
    body = body.replace("__VERSION__", version)
    body = body.replace("__CHANGELOG__", changelog_section(version) or "—")
    data = {
        "tag_name": f"v{version}",
        "name": f"Vela {version} — Remote Play для PlayStation (macOS)",
        "body": body,
        "draft": False,
        "prerelease": False,
    }
    json.dump(data, sys.stdout, ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
