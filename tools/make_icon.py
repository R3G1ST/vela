#!/usr/bin/env python3
"""Собирает macOS .icns из assets/vela.svg."""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "assets" / "vela.svg"
ICONSET = ROOT / "build" / "vela.iconset"
ICNS = ROOT / "packaging" / "vela.icns"

# (имя файла iconutil, пиксельный размер)
VARIANTS = [
    ("icon_16x16.png", 16),
    ("icon_16x16@2x.png", 32),
    ("icon_32x32.png", 32),
    ("icon_32x32@2x.png", 64),
    ("icon_128x128.png", 128),
    ("icon_128x128@2x.png", 256),
    ("icon_256x256.png", 256),
    ("icon_256x256@2x.png", 512),
    ("icon_512x512.png", 512),
    ("icon_512x512@2x.png", 1024),
]


def main() -> int:
    app = QGuiApplication(sys.argv)
    renderer = QSvgRenderer(str(SVG))
    if not renderer.isValid():
        print("не удалось прочитать SVG", file=sys.stderr)
        return 1

    shutil.rmtree(ICONSET, ignore_errors=True)
    ICONSET.mkdir(parents=True)

    for name, size in VARIANTS:
        image = QImage(QSize(size, size), QImage.Format_ARGB32)
        image.fill(Qt.transparent)
        painter = QPainter(image)
        painter.setRenderHint(QPainter.Antialiasing)
        renderer.render(painter)
        painter.end()
        image.save(str(ICONSET / name))

    subprocess.run(["iconutil", "-c", "icns", str(ICONSET), "-o", str(ICNS)], check=True)
    print("готово:", ICNS, ICNS.stat().st_size, "байт")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
