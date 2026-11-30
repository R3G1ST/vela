# -*- mode: python ; coding: utf-8 -*-
"""Сборка Vela через PyInstaller.

Запуск из корня репозитория:
    pyinstaller --noconfirm packaging/vela.spec
"""
import os

ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))

datas = [
    (os.path.join(ROOT, "vela", "ui"), "vela/ui"),
    (os.path.join(ROOT, "vela", "translations"), "vela/translations"),
]

a = Analysis(
    [os.path.join(SPECPATH, "entry.py")],
    pathex=[ROOT],
    binaries=[],
    datas=datas,
    hiddenimports=["PySide6.QtQuick", "PySide6.QtQml", "PySide6.QtGui", "PySide6.QtWidgets", "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngineCore", "PySide6.QtWebChannel"],
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "unittest", "pydoc"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Vela",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="Vela",
)

app = BUNDLE(
    coll,
    name="Vela.app",
    icon=os.path.join(ROOT, "packaging", "vela.icns"),
    bundle_identifier="local.vela.app",
    info_plist={
        "CFBundleName": "Vela",
        "CFBundleDisplayName": "Vela",
        "CFBundleShortVersionString": "1.3.0",
        "NSHighResolutionCapable": True,
        "NSLocalNetworkUsageDescription": "Vela ищет консоли PlayStation в локальной сети для подключения.",
        "LSMinimumSystemVersion": "12.0",
    },
)
