"""Просмотр логов приложения: хвост файла, фильтры, открытие каталога."""
from __future__ import annotations

from PySide6.QtCore import Property, QCoreApplication, QObject, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices

from .logging_setup import log_path

MAX_LINES = 500
TAIL_BYTES = 256 * 1024


class Logs(QObject):
    changed = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._filter = ""
        self._level = "all"

    @Property(str, constant=True)
    def path(self) -> str:
        return str(log_path())

    @Property(str, notify=changed)
    def filterText(self) -> str:
        return self._filter

    @filterText.setter
    def filterText(self, value: str) -> None:
        value = value or ""
        if value != self._filter:
            self._filter = value
            self.changed.emit()

    @Property(str, notify=changed)
    def level(self) -> str:
        return self._level

    @level.setter
    def level(self, value: str) -> None:
        if value in ("all", "INFO", "WARNING", "ERROR") and value != self._level:
            self._level = value
            self.changed.emit()

    def read_lines(self) -> list[str]:
        path = log_path()
        try:
            with path.open("rb") as fh:
                fh.seek(0, 2)
                size = fh.tell()
                fh.seek(max(0, size - TAIL_BYTES))
                data = fh.read().decode("utf-8", errors="replace")
        except OSError:
            return []
        return data.splitlines()[-MAX_LINES:]

    def filtered_lines(self) -> list[str]:
        lines = self.read_lines()
        if self._level != "all":
            lines = [line for line in lines if f" {self._level} " in line or line.startswith(self._level)]
        if self._filter:
            needle = self._filter.lower()
            lines = [line for line in lines if needle in line.lower()]
        return lines

    @Property(str, notify=changed)
    def content(self) -> str:
        lines = self.filtered_lines()
        if not lines:
            return QCoreApplication.translate("backend", 'Лог пуст или не найден по фильтру.')
        return "\n".join(lines)

    @Property(int, notify=changed)
    def lineCount(self) -> int:
        return len(self.filtered_lines())

    @Property(int, notify=changed)
    def totalLines(self) -> int:
        return len(self.read_lines())

    @Slot()
    def refresh(self) -> None:
        self.changed.emit()

    @Slot()
    def openFolder(self) -> None:
        path = log_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.parent)))

    @Slot(result=bool)
    def clear(self) -> bool:
        try:
            log_path().write_text("", encoding="utf-8")
        except OSError:
            return False
        self.changed.emit()
        return True
