"""Учётная запись PSN (хранение токена и статус).

Полноценный OAuth-вход выполняет ядро chiaki-ng; здесь хранится и
отображается токен, который это ядро использует. Без токена экран
показывает состояние «не подключено».
"""
from __future__ import annotations

import base64
import time
from typing import Any

from PySide6.QtCore import Property, QCoreApplication, QObject, Signal

from .store import load_json, save_json


class PsnAccount(QObject):
    changed = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        data = load_json("psn.json", {})
        self._token = str(data.get("token") or "")
        self._refresh_token = str(data.get("refresh_token") or "")
        self._account_id = str(data.get("account_id") or "")
        self._updated_at = float(data.get("updated_at") or 0)
        self._expires_at = float(data.get("expires_at") or 0)

    @Property(bool, notify=changed)
    def hasToken(self) -> bool:
        return bool(self._token)

    @Property(str, notify=changed)
    def refreshToken(self) -> str:
        return self._refresh_token

    @Property(float, notify=changed)
    def expiresAt(self) -> float:
        return self._expires_at

    @Property(str, notify=changed)
    def accountId(self) -> str:
        if not self._account_id:
            return "—"
        if len(self._account_id) <= 10:
            return self._account_id
        return f"{self._account_id[:6]}…{self._account_id[-4:]}"

    @Property(str, notify=changed)
    def statusLabel(self) -> str:
        if not self._token:
            return QCoreApplication.translate("backend", 'Не подключено')
        minutes = max(0, int((time.time() - self._updated_at) // 60))
        if minutes < 1:
            return QCoreApplication.translate("backend", 'Токен обновлён только что')
        if minutes < 60:
            return QCoreApplication.translate("backend", 'Токен обновлён %1 мин назад').replace("%1", str(minutes))
        return QCoreApplication.translate("backend", 'Токен обновлён %1 ч назад').replace("%1", str(minutes // 60))

    @Property(str, notify=changed)
    def tokenPreview(self) -> str:
        if not self._token:
            return "—"
        return f"{self._token[:4]}…{self._token[-4:]}"

    def _save(self) -> None:
        save_json(
            "psn.json",
            {
                "token": self._token,
                "refresh_token": self._refresh_token,
                "account_id": self._account_id,
                "updated_at": self._updated_at,
                "expires_at": self._expires_at,
            },
        )
        self.changed.emit()

    def set_token(
        self,
        token: str,
        account_id: str = "",
        refresh_token: str = "",
        expires_in: int = 0,
    ) -> None:
        token = token.strip()
        self._token = token
        if refresh_token:
            self._refresh_token = refresh_token
        if account_id:
            self._account_id = account_id.strip()
        elif token:
            # Account ID в chiaki — base64 от "id:<число>"; из токена его не
            # вывести, поэтому оставляем прежний или пустой.
            self._account_id = self._account_id
        self._updated_at = time.time() if token else 0
        self._expires_at = (time.time() + expires_in) if (token and expires_in > 0) else 0
        self._save()

    def update_tokens(self, access_token: str, refresh_token: str = "", expires_in: int = 0) -> None:
        self._token = access_token or self._token
        if refresh_token:
            self._refresh_token = refresh_token
        self._updated_at = time.time()
        self._expires_at = (time.time() + expires_in) if expires_in > 0 else 0
        self._save()

    def clear(self) -> None:
        self._token = ""
        self._refresh_token = ""
        self._account_id = ""
        self._updated_at = 0
        self._expires_at = 0
        self._save()

    @staticmethod
    def encode_account_id(numeric_id: str) -> str:
        """Кодирует числовой PSN ID в Account-ID (base64 от 'id:<id>')."""
        raw = f"id:{numeric_id}".encode()
        return base64.b64encode(raw).decode()
