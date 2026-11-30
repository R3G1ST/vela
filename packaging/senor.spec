# -*- mode: python ; coding: utf-8 -*-
"""Сборка Senor через PyInstaller.

Запуск из корня репозитория:
    pyinstaller --noconfirm packaging/senor.spec
"""
import os

ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))

datas = [
    (os.path.join(ROOT, "senor", "ui"), "senor/ui"),
    (os.path.join(ROOT, "senor", "translations"), "senor/translations"),
]

a = Analysis(
    [os.path.join(SPECPATH, "entry.py")],
    pathex=[ROOT],
    binaries=[],
    datas=datas,
    hiddenimports=["PySide6.QtQuick", "PySide6.QtQml", "PySide6.QtGui"],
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
    name="Senor",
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
    name="Senor",
)

app = BUNDLE(
    coll,
    name="Senor.app",
    icon=None,
    bundle_identifier="local.senor.app",
    info_plist={
        "CFBundleName": "Senor",
        "CFBundleDisplayName": "Senor",
        "CFBundleShortVersionString": "0.1.0",
        "NSHighResolutionCapable": True,
        "LSMinimumSystemVersion": "12.0",
    },
)
