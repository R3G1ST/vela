# -*- coding: utf-8 -*-
"""Применяет английский словарь к senor/translations/senor_en.ts.

Использование: python3 tools/apply_en.py
"""
import os
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from en_strings import EN  # noqa: E402

TS = os.path.join(ROOT, "senor", "translations", "senor_en.ts")


def main() -> int:
    tree = ET.parse(TS)
    root = tree.getroot()
    filled = 0
    missing = []
    for ctx in root.findall("context"):
        for msg in ctx.findall("message"):
            src = msg.findtext("source") or ""
            tr = msg.find("translation")
            if tr is None:
                tr = ET.SubElement(msg, "translation")
            if src in EN:
                tr.text = EN[src]
                tr.attrib.pop("type", None)
                filled += 1
            else:
                missing.append(src)
    tree.write(TS, encoding="utf-8", xml_declaration=True)
    print(f"переведено {filled}, без перевода {len(set(missing))}")
    for src in sorted(set(missing)):
        print("  -", repr(src))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
