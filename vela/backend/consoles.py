"""Модель консолей: объект Console и список ConsoleListModel."""
from __future__ import annotations

import ipaddress
import re
import uuid
from typing import Any, Iterable

from PySide6.QtCore import QAbstractListModel, QCoreApplication, QModelIndex, Property, QObject, Qt, Signal

from .store import load_json, save_json

STATUSES = ("online", "standby", "offline", "unknown")

HOST_RE = re.compile(r"^(?=.{1,253}$)([a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)*[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$")


def is_valid_address(address: str) -> bool:
    """Пустой адрес допустим (консоль без адреса), иначе IPv4 или хост."""
    address = address.strip()
    if not address:
        return True
    try:
        ipaddress.ip_address(address)
        return True
    except ValueError:
        pass
    # Похоже на IPv4, но невалидно (999.1.1.1) — не путаем с именем хоста.
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", address):
        return False
    return bool(HOST_RE.match(address))


class Console(QObject):
    changed = Signal()

    def __init__(self, data: dict[str, Any] | None = None, parent: QObject | None = None) -> None:
        super().__init__(parent)
        data = data or {}
        self._id = str(data.get("id") or uuid.uuid4())
        self._name = str(data.get("name") or "PlayStation")
        self._model = str(data.get("model") or "PS5")
        self._address = str(data.get("address") or "")
        self._status = str(data.get("status") or "unknown")
        self._last_seen = str(data.get("last_seen") or "")
        self._demo = bool(data.get("demo", False))
        self._chiaki_name = str(data.get("chiaki_name") or "")
        self._mac = str(data.get("mac") or "")
        self._regist_key = str(data.get("regist_key") or "")

    # --- свойства, доступные из QML -------------------------------------
    @Property(str, notify=changed)
    def id(self) -> str:
        return self._id

    @Property(str, notify=changed)
    def name(self) -> str:
        return self._name

    @Property(str, notify=changed)
    def modelName(self) -> str:
        return self._model

    @Property(str, notify=changed)
    def address(self) -> str:
        return self._address

    @Property(str, notify=changed)
    def status(self) -> str:
        return self._status

    @Property(str, notify=changed)
    def lastSeen(self) -> str:
        return self._last_seen

    @Property(bool, notify=changed)
    def demo(self) -> bool:
        return self._demo

    @Property(str, notify=changed)
    def chiakiName(self) -> str:
        return self._chiaki_name

    @Property(str, notify=changed)
    def streamName(self) -> str:
        return self._chiaki_name or self._name

    @Property(str, notify=changed)
    def mac(self) -> str:
        return self._mac

    @Property(str, notify=changed)
    def registKey(self) -> str:
        return self._regist_key

    @Property(str, notify=changed)
    def statusLabel(self) -> str:
        return {
            "online": QCoreApplication.translate("backend", 'В сети'),
            "standby": QCoreApplication.translate("backend", 'Спящий режим'),
            "offline": QCoreApplication.translate("backend", 'Не в сети'),
        }.get(self._status, QCoreApplication.translate("backend", 'Неизвестно'))

    @Property(bool, notify=changed)
    def online(self) -> bool:
        return self._status == "online"

    # --- изменение ------------------------------------------------------
    def update(self, **fields: Any) -> None:
        dirty = False
        for key, value in fields.items():
            attr = f"_{key}"
            if hasattr(self, attr) and getattr(self, attr) != value:
                setattr(self, attr, value)
                dirty = True
        if dirty:
            self.changed.emit()

    def set_status(self, status: str) -> None:
        if status in STATUSES:
            self.update(status=status)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self._id,
            "name": self._name,
            "model": self._model,
            "address": self._address,
            "status": self._status,
            "last_seen": self._last_seen,
            "demo": self._demo,
            "chiaki_name": self._chiaki_name,
            "mac": self._mac,
            "regist_key": self._regist_key,
        }


class ConsoleListModel(QAbstractListModel):
    countChanged = Signal()
    currentChanged = Signal()
    changed = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._items: list[Console] = []
        self._current = -1
        for raw in load_json("consoles.json", []):
            if isinstance(raw, dict):
                self._append(Console(raw), save=False)

    # --- QAbstractListModel --------------------------------------------
    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:  # noqa: N802
        return 0 if parent.isValid() else len(self._items)

    def data(self, index: QModelIndex, role: int = Qt.DisplayRole):  # noqa: N802
        if not index.isValid() or not (0 <= index.row() < len(self._items)):
            return None
        item = self._items[index.row()]
        if role == Qt.DisplayRole:
            return item.name
        if role == Qt.UserRole:
            return item
        return None

    def roleNames(self) -> dict[int, bytes]:  # noqa: N802
        return {Qt.DisplayRole: b"name", Qt.UserRole: b"entry"}

    # --- API ------------------------------------------------------------
    @Property(int, notify=countChanged)
    def count(self) -> int:
        return len(self._items)

    @Property(QObject, notify=currentChanged)
    def current(self) -> Console | None:
        if 0 <= self._current < len(self._items):
            return self._items[self._current]
        return None

    @Property(int, notify=currentChanged)
    def currentIndex(self) -> int:
        return self._current

    def at(self, row: int) -> Console | None:
        return self._items[row] if 0 <= row < len(self._items) else None

    def add(
        self,
        name: str,
        model_name: str = "PS5",
        address: str = "",
        status: str = "unknown",
        demo: bool = False,
        chiaki_name: str = "",
        mac: str = "",
        regist_key: str = "",
        save: bool = True,
    ) -> Console:
        item = Console(
            {
                "name": name,
                "model": model_name,
                "address": address,
                "status": status,
                "demo": demo,
                "chiaki_name": chiaki_name,
                "mac": mac,
                "regist_key": regist_key,
            }
        )
        self._append(item, save=save)
        if self._current < 0:
            self.select(len(self._items) - 1)
        return item

    def _append(self, item: Console, save: bool) -> None:
        row = len(self._items)
        self.beginInsertRows(QModelIndex(), row, row)
        item.changed.connect(lambda i=item: self._on_item_changed(i))
        self._items.append(item)
        self.endInsertRows()
        self.countChanged.emit()
        self.changed.emit()
        if save:
            self._save()

    def _on_item_changed(self, item: Console) -> None:
        try:
            row = self._items.index(item)
        except ValueError:
            return
        index = self.index(row)
        self.dataChanged.emit(index, index)
        self._save()

    def remove_at(self, row: int) -> None:
        if not (0 <= row < len(self._items)):
            return
        self.beginRemoveRows(QModelIndex(), row, row)
        self._items.pop(row)
        self.endRemoveRows()
        if self._current >= len(self._items):
            self._current = len(self._items) - 1
        self.countChanged.emit()
        self.currentChanged.emit()
        self.changed.emit()
        self._save()

    def update_console(
        self,
        row: int,
        name: str,
        address: str,
        chiaki_name: str = "",
    ) -> bool:
        item = self.at(row)
        if item is None:
            return False
        item.update(name=name.strip() or item.name, address=address.strip(), chiaki_name=chiaki_name.strip())
        return True

    def select(self, row: int) -> None:
        if 0 <= row < len(self._items) and row != self._current:
            self._current = row
            self.currentChanged.emit()

    def select_id(self, console_id: str) -> None:
        for row, item in enumerate(self._items):
            if item.id == console_id:
                self.select(row)
                return

    def replace_all(self, items: Iterable[Console]) -> None:
        self.beginResetModel()
        self._items = list(items)
        self.endResetModel()
        if self._current >= len(self._items):
            self._current = len(self._items) - 1
        self.countChanged.emit()
        self.currentChanged.emit()
        self.changed.emit()

    def remove_demo(self) -> int:
        """Удаляет демонстрационные записи, оставшиеся от ранних версий."""
        removed = 0
        for row in range(len(self._items) - 1, -1, -1):
            if self._items[row].demo:
                self.remove_at(row)
                removed += 1
        return removed

    def _save(self) -> None:
        save_json("consoles.json", [item.to_dict() for item in self._items])
