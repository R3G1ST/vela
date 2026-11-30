"""Локализация: выбор языка и установка QTranslator.

Исходный язык интерфейса — русский, английский подключается каталогом
`senor/translations/senor_en.qm`.
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QCoreApplication, QLocale, QTranslator

TRANSLATIONS_DIR = Path(__file__).resolve().parent / "translations"
SUPPORTED = ("system", "ru", "en")
_current: QTranslator | None = None


def resolve_language(setting: str) -> str:
    if setting in ("ru", "en"):
        return setting
    locale = QLocale.system().name()  # ru_RU, en_US, ...
    if locale.startswith("ru"):
        return "ru"
    return "en"


def install(app: QCoreApplication, language: str) -> QTranslator | None:
    """Ставит перевод для языка; для русского (источника) — снимает перевод."""
    global _current
    if _current is not None:
        app.removeTranslator(_current)
        _current = None
    if language == "ru":
        return None
    translator = QTranslator(app)
    if translator.load(str(TRANSLATIONS_DIR / f"senor_{language}.qm")):
        app.installTranslator(translator)
        _current = translator
        return translator
    return None


def catalog_path(language: str) -> Path:
    return TRANSLATIONS_DIR / f"senor_{language}.qm"
