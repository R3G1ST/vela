"""Клавиатурная навигация в стиле геймпада.

Стрелки перемещают фокус между фокусируемыми элементами, Esc — назад.
Текстовые поля, комбобоксы и слайдеры получают стрелки сами.
"""
from __future__ import annotations

from PySide6.QtCore import QEvent, QMetaObject, QObject, Q_ARG, Qt
from PySide6.QtGui import QGuiApplication

TEXT_CLASSES = ("TextField", "TextInput", "TextEdit")
WIDGET_CLASSES = ("ComboBox", "Slider", "SpinBox")


class KeyRouter(QObject):
    def __init__(self, window, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._window = window

    def _focused_class(self) -> str:
        obj = QGuiApplication.focusObject()
        return obj.metaObject().className() if obj is not None else ""

    def _call(self, method: str, argument=None) -> None:
        if argument is None:
            QMetaObject.invokeMethod(self._window, method)
        else:
            QMetaObject.invokeMethod(self._window, method, Q_ARG("QVariant", argument))

    def eventFilter(self, obj, event) -> bool:  # noqa: N802
        if event.type() != QEvent.KeyPress or self._window is None:
            return False
        focused_window = QGuiApplication.focusWindow()
        if focused_window is not None and focused_window is not self._window:
            return False

        key = event.key()
        if key == Qt.Key_Escape:
            self._call("goBack")
            return True
        if key not in (Qt.Key_Up, Qt.Key_Down, Qt.Key_Left, Qt.Key_Right):
            return False

        name = self._focused_class()
        # В тексте стрелки влево/вправо двигают каретку.
        if any(token in name for token in TEXT_CLASSES) and key in (Qt.Key_Left, Qt.Key_Right):
            return False
        # Комбобоксы и слайдеры сами обрабатывают стрелки.
        if any(token in name for token in WIDGET_CLASSES):
            return False

        self._call("moveFocus", 1 if key in (Qt.Key_Down, Qt.Key_Right) else -1)
        return True


def install(window, app) -> KeyRouter:
    router = KeyRouter(window)
    app.installEventFilter(router)
    return router
