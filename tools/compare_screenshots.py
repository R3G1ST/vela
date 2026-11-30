#!/usr/bin/env python3
"""Сравнение скриншотов с эталоном (регрессия интерфейса).

Использование:
    python tools/compare_screenshots.py
    python tools/compare_screenshots.py --threshold 0.3 --write-diff
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PySide6.QtGui import QColor, QImage

ROOT = Path(__file__).resolve().parent.parent
CURRENT = ROOT / "screenshots"
BASELINE = CURRENT / "baseline"


def load(path: Path) -> QImage:
    return QImage(str(path)).convertToFormat(QImage.Format_RGB32)


def diff_ratio(first: QImage, second: QImage, tolerance: int = 10) -> float:
    """Доля пикселей, отличающихся сильнее допуска."""
    if first.isNull() or second.isNull():
        return 1.0
    if first.size() != second.size():
        return 1.0
    a = bytes(first.constBits())
    b = bytes(second.constBits())
    total = first.width() * first.height()
    if total == 0:
        return 0.0
    changed = 0
    for i in range(0, len(a), 4):
        if (
            abs(a[i] - b[i]) > tolerance
            or abs(a[i + 1] - b[i + 1]) > tolerance
            or abs(a[i + 2] - b[i + 2]) > tolerance
        ):
            changed += 1
    return changed / total


def write_diff(first: QImage, second: QImage, path: Path, tolerance: int = 10) -> None:
    out = QImage(first.size(), QImage.Format_RGB32)
    w, h = first.width(), first.height()
    a = bytes(first.constBits())
    b = bytes(second.constBits())
    out_bytes = bytearray(len(a))
    for y in range(h):
        for x in range(w):
            i = (y * w + x) * 4
            delta = max(abs(a[i] - b[i]), abs(a[i + 1] - b[i + 1]), abs(a[i + 2] - b[i + 2]))
            if delta > tolerance:
                out_bytes[i:i + 4] = bytes((60, 60, 220, 255))
            else:
                out_bytes[i:i + 4] = bytes((245, 245, 245, 255))
    out = QImage(bytes(out_bytes), w, h, QImage.Format_RGB32).copy()
    out.save(str(path))


def compare(
    baseline: Path = BASELINE,
    current: Path = CURRENT,
    threshold: float = 0.5,
    tolerance: int = 10,
    write_diffs: bool = False,
) -> tuple[list[str], list[str]]:
    """Возвращает (провалы, предупреждения). threshold — в процентах."""
    failures: list[str] = []
    warnings: list[str] = []
    if not baseline.is_dir():
        return ["эталоны не найдены: " + str(baseline)], warnings

    for ref in sorted(baseline.glob("*.png")):
        cur = current / ref.name
        if not cur.exists():
            failures.append(f"{ref.name}: текущий скриншот отсутствует")
            continue
        ratio = diff_ratio(load(ref), load(cur), tolerance) * 100
        if ratio > threshold:
            failures.append(f"{ref.name}: {ratio:.2f}% пикселей отличаются (порог {threshold}%)")
            if write_diffs:
                write_diff(load(ref), load(cur), current / f"diff-{ref.name}", tolerance)
        elif ratio > threshold / 2:
            warnings.append(f"{ref.name}: {ratio:.2f}% (близко к порогу)")

    for extra in sorted(current.glob("*.png")):
        if extra.name not in {p.name for p in baseline.glob("*.png")}:
            warnings.append(f"{extra.name}: нет эталона")
    return failures, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Сравнение скриншотов Senor с эталоном")
    parser.add_argument("--baseline", type=Path, default=BASELINE)
    parser.add_argument("--current", type=Path, default=CURRENT)
    parser.add_argument("--threshold", type=float, default=0.5, help="порог в процентах")
    parser.add_argument("--tolerance", type=int, default=10, help="допуск на канал 0-255")
    parser.add_argument("--write-diff", action="store_true", help="сохранить diff-*.png")
    args = parser.parse_args()

    failures, warnings = compare(
        args.baseline, args.current, args.threshold, args.tolerance, args.write_diff
    )
    for warning in warnings:
        print("warning:", warning)
    for failure in failures:
        print("error:", failure)
    if failures:
        print(f"регрессий: {len(failures)}")
        return 1
    print(f"ok: скриншоты совпадают с эталоном (предупреждений: {len(warnings)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
