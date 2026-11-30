"""Информация о раскладках контроллеров из конфигурации chiaki-ng."""
from __future__ import annotations

from PySide6.QtCore import Property, QCoreApplication, QObject, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices

from . import chiaki_import


class ControllersInfo(QObject):
    changed = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._ids: list[str] = []
        self._path = ""
        self.refresh()

    @Property(int, notify=changed)
    def count(self) -> int:
        return len(self._ids)

    @Property(str, notify=changed)
    def ids(self) -> str:
        return ", ".join(self._ids)

    @Property(str, notify=changed)
    def summary(self) -> str:
        tr = lambda text: QCoreApplication.translate("backend", text)  # noqa: E731
        if not self._path:
            return tr("Конфигурация chiaki-ng не найдена")
        if not self._ids:
            return tr("Сохранённых раскладок нет — используется раскладка по умолчанию")
        return tr("Сохранённых раскладок: %1").replace("%1", str(len(self._ids)))

    @Property(bool, notify=changed)
    def hasConfig(self) -> bool:
        return bool(self._path)

    @Slot()
    def refresh(self) -> None:
        ids, path = chiaki_import.load_controller_ids()
        self._ids = ids
        self._path = str(path or "")
        self.changed.emit()

    @Slot()
    def openConfigFolder(self) -> None:
        if not self._path:
            return
        from pathlib import Path

        folder = Path(self._path).parent
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(folder)))
