"""Вход в PSN через встроенный браузер и обмен кода на токен.

Повторяет поток chiaki-ng: OAuth-страница Sony → redirect с `code` →
POST на token endpoint → access_token и user_id → Account ID.
"""
from __future__ import annotations

import base64
import json
import logging
import os
import struct
import sys
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

CLIENT_ID = "ba495a24-818c-472b-b12d-ff231c1b5745"
CLIENT_SECRET = "mvaiZkRsAsI1IBkY"
REDIRECT = "https://remoteplay.dl.playstation.net/remoteplay/redirect"
TOKEN_URL = "https://auth.api.sonyentertainmentnetwork.com/2.0/oauth/token"
SCOPE = (
    "psn:clientapp referenceDataService:countryConfig.read "
    "pushNotification:webSocket.desktop.connect "
    "sessionManager:remotePlaySession.system.update"
)
LOGIN_URL = (
    "https://auth.api.sonyentertainmentnetwork.com/2.0/oauth/authorize"
    "?service_entity=urn:service-entity:psn&response_type=code"
    f"&client_id={CLIENT_ID}"
    f"&redirect_uri={urllib.parse.quote(REDIRECT, safe='')}"
    "&scope=psn%3Aclientapp%20referenceDataService%3AcountryConfig.read"
    "%20pushNotification%3AwebSocket.desktop.connect"
    "%20sessionManager%3AremotePlaySession.system.update"
    "&request_locale=ru_RU&ui=pr&service_logo=ps&layout_type=popup"
    "&smcid=remoteplay&prompt=always&PlatformPrivacyWs1=minimal"
)


def _configure_webengine() -> None:
    """В бандле PyInstaller helper Chromium лежит внутри фреймворка."""
    if "QTWEBENGINEPROCESS_PATH" in os.environ:
        return
    roots = []
    if getattr(sys, "_MEIPASS", None):
        roots.append(Path(sys._MEIPASS))
    roots.append(Path(__file__).resolve().parents[2])
    relative = Path(
        "PySide6/Qt/lib/QtWebEngineCore.framework/Versions/Resources/Helpers/"
        "QtWebEngineProcess.app/Contents/MacOS/QtWebEngineProcess"
    )
    for root in roots:
        candidate = root / relative
        if candidate.exists():
            os.environ["QTWEBENGINEPROCESS_PATH"] = str(candidate)
            framework = candidate.parents[4]
            resources = framework / "Resources"
            if resources.is_dir():
                os.environ.setdefault("QTWEBENGINE_RESOURCES_PATH", str(resources))
                locales = resources / "qtwebengine_locales"
                if locales.is_dir():
                    os.environ.setdefault("QTWEBENGINE_LOCALES_PATH", str(locales))
            return


def _basic_auth() -> str:
    raw = f"{CLIENT_ID}:{CLIENT_SECRET}".encode()
    return base64.b64encode(raw).decode()


def account_id_from_user_id(user_id: str) -> str:
    """Account ID = base64 от little-endian int64 (как в chiaki-ng)."""
    value = int(str(user_id).strip())
    return base64.b64encode(struct.pack("<q", value)).decode()


def exchange_code(code: str, timeout: float = 20.0) -> dict[str, Any]:
    """Меняет OAuth-код на токен и Account ID."""
    body = urllib.parse.urlencode(
        {
            "grant_type": "authorization_code",
            "code": code,
            "scope": SCOPE,
            "redirect_uri": REDIRECT,
        }
    ).encode()
    request = urllib.request.Request(
        TOKEN_URL,
        data=body,
        headers={
            "Authorization": f"Basic {_basic_auth()}",
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "Vela/1.0 (+https://github.com/R3G1ST/vela)",
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    access_token = payload.get("access_token")
    if not access_token:
        raise RuntimeError("PSN не вернул access_token")

    info_request = urllib.request.Request(
        f"{TOKEN_URL}/{access_token}",
        headers={
            "Authorization": f"Basic {_basic_auth()}",
            "User-Agent": "Vela/1.0 (+https://github.com/R3G1ST/vela)",
        },
    )
    with urllib.request.urlopen(info_request, timeout=timeout) as response:
        info = json.loads(response.read().decode("utf-8"))
    user_id = info.get("user_id")
    if not user_id:
        raise RuntimeError("PSN не вернул user_id")

    return {
        "access_token": access_token,
        "refresh_token": payload.get("refresh_token", ""),
        "expires_in": int(payload.get("expires_in") or 0),
        "account_id": account_id_from_user_id(user_id),
        "user_id": str(user_id),
    }


def refresh_access_token(refresh_token: str, timeout: float = 20.0) -> dict[str, Any]:
    """Обновляет access_token по refresh_token (без повторного входа)."""
    if not refresh_token:
        raise RuntimeError("нет refresh_token — войдите в PSN заново")
    body = urllib.parse.urlencode(
        {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "scope": SCOPE,
            "redirect_uri": REDIRECT,
        }
    ).encode()
    request = urllib.request.Request(
        TOKEN_URL,
        data=body,
        headers={
            "Authorization": f"Basic {_basic_auth()}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not payload.get("access_token"):
        raise RuntimeError("PSN не вернул access_token")
    return {
        "access_token": payload["access_token"],
        "refresh_token": payload.get("refresh_token", refresh_token),
        "expires_in": int(payload.get("expires_in") or 0),
    }


def code_from_redirect(url: str) -> str | None:
    """Достаёт code из redirect-URL, фрагмента `code=...` или голого кода."""
    text = (url or "").strip()
    if not text:
        return None
    if "code=" in text:
        tail = text.split("code=", 1)[1]
        code = tail.split("&", 1)[0].split("#", 1)[0]
        code = urllib.parse.unquote(code)
        return code or None
    # Обрезанный хвост вида "ode=DFM5Zg&cid=...".
    if "cid=" in text and "=" in text:
        head = text.split("&cid=", 1)[0]
        if "=" in head:
            return head.rsplit("=", 1)[1] or None
    # Пользователь мог вставить только сам код.
    if len(text) >= 8 and all(ch.isalnum() or ch in "-_" for ch in text):
        return text
    return None


def describe_error(exc: Exception) -> str:
    """Понятное описание ошибки обмена кода."""
    if isinstance(exc, urllib.error.HTTPError):
        try:
            body = exc.read().decode("utf-8", errors="replace")[:200]
        except Exception:
            body = ""
        return f"HTTP {exc.code}: {body or exc.reason}"
    if isinstance(exc, urllib.error.URLError):
        return f"сеть: {exc.reason}"
    return str(exc)


class PsnLoginDialog:  # создаётся лениво, чтобы не тянуть QtWebEngine в тесты
    """Диалог входа: встроенный браузер, ручная вставка URL, системный браузер."""

    def __init__(self, parent=None) -> None:
        _configure_webengine()
        from PySide6.QtCore import QObject, QUrl, Signal
        from PySide6.QtWidgets import (
            QDialog,
            QHBoxLayout,
            QLabel,
            QLineEdit,
            QPushButton,
            QVBoxLayout,
        )
        from PySide6.QtWebEngineWidgets import QWebEngineView

        self.result: dict[str, Any] | None = None
        self._code_handled = False
        self._busy = False

        class _Bridge(QObject):
            ok = Signal(object)
            err = Signal(str)

        self._bridge = _Bridge()

        dialog = QDialog(parent)
        dialog.setWindowTitle("Вход в PSN")
        dialog.resize(540, 760)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(10, 10, 10, 10)

        hint = QLabel(
            "Войдите в аккаунт PlayStation. После входа окно закроется само.\n"
            "Если страница не открывается — вставьте ссылку из браузера ниже."
        )
        hint.setWordWrap(True)
        layout.addWidget(hint)

        view = QWebEngineView(dialog)
        view.load(QUrl(LOGIN_URL))
        layout.addWidget(view, 1)

        self._status = QLabel("Ожидаю вход…")
        self._status.setWordWrap(True)
        layout.addWidget(self._status)

        manual_row = QHBoxLayout()
        self._manual = QLineEdit(dialog)
        self._manual.setPlaceholderText("https://remoteplay.dl.playstation.net/remoteplay/redirect?code=…")
        paste = QPushButton("Вставить ссылку", dialog)
        manual_row.addWidget(self._manual, 1)
        manual_row.addWidget(paste)
        layout.addLayout(manual_row)

        browser_row = QHBoxLayout()
        external = QPushButton("Открыть в браузере", dialog)
        cancel = QPushButton("Отмена", dialog)
        browser_row.addWidget(external)
        browser_row.addStretch(1)
        browser_row.addWidget(cancel)
        layout.addLayout(browser_row)

        self._dialog = dialog
        self._view = view

        def on_url(url) -> None:
            code = code_from_redirect(url.toString())
            if code:
                self._handle_code(code)

        def on_manual() -> None:
            code = code_from_redirect(self._manual.text().strip())
            if code:
                self._handle_code(code)
            else:
                self._status.setText("В ссылке нет параметра code")

        def on_external() -> None:
            from PySide6.QtCore import QUrl as _QUrl
            from PySide6.QtGui import QDesktopServices

            QDesktopServices.openUrl(_QUrl(LOGIN_URL))
            self._status.setText(
                "Войдите в браузере и скопируйте адрес страницы после входа сюда."
            )

        self._bridge.ok.connect(self._on_exchange_ok)
        self._bridge.err.connect(self._on_exchange_err)
        view.urlChanged.connect(on_url)
        paste.clicked.connect(on_manual)
        external.clicked.connect(on_external)
        cancel.clicked.connect(dialog.reject)

        self._dialog = dialog

    def exec(self) -> int:
        return self._dialog.exec()

    def _handle_code(self, code: str) -> None:
        if self._code_handled or self._busy:
            return
        self._code_handled = True
        self._busy = True
        self._status.setText("Получаю токен…")
        import threading

        def worker() -> None:
            try:
                data = exchange_code(code, timeout=30.0)
                self._bridge.ok.emit(data)
            except Exception as exc:  # noqa: BLE001
                self._bridge.err.emit(describe_error(exc))

        threading.Thread(target=worker, daemon=True).start()

    def _on_exchange_ok(self, data: dict[str, Any]) -> None:
        self._busy = False
        self.result = data
        self._status.setText("Готово: аккаунт подключён")
        self._dialog.accept()

    def _on_exchange_err(self, message: str) -> None:
        self._busy = False
        self._code_handled = False
        logging.getLogger("vela.psn").warning("PSN login failed: %s", message)
        self._status.setText(f"Не удалось войти: {message}")
        self._dialog.setWindowTitle("Вход в PSN — ошибка")
