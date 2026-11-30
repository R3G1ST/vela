"""Проверка обновлений через GitHub Releases."""
from __future__ import annotations

import json
import os
import threading
import urllib.request
from typing import Any, Callable

from PySide6.QtCore import Property, QCoreApplication, QObject, Signal

from ..version import APP_VERSION
from .launcher import compare_versions, parse_version

DEFAULT_URL = os.environ.get(
    "VELA_UPDATE_URL", "https://api.github.com/repos/vela-player/vela/releases/latest"
)


def fetch_latest(url: str = DEFAULT_URL, timeout: float = 5.0) -> dict[str, Any]:
    request = urllib.request.Request(url, headers={"User-Agent": "Vela"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


class UpdateChecker(QObject):
    changed = Signal()

    def __init__(
        self,
        fetch: Callable[[], dict[str, Any]] | None = None,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._fetch = fetch or (lambda: fetch_latest())
        self._status = "idle"      # idle | checking | available | none | error
        self._latest = ""
        self._url = ""
        self._thread: threading.Thread | None = None

    @Property(str, notify=changed)
    def status(self) -> str:
        return self._status

    @Property(str, notify=changed)
    def latestVersion(self) -> str:
        return self._latest

    @Property(str, notify=changed)
    def releaseUrl(self) -> str:
        return self._url

    @Property(str, notify=changed)
    def statusText(self) -> str:
        tr = lambda text: QCoreApplication.translate("backend", text)  # noqa: E731
        if self._status == "checking":
            return tr("Проверка обновлений…")
        if self._status == "available":
            return tr("Доступна версия %1").replace("%1", self._latest)
        if self._status == "none":
            return tr("У вас последняя версия")
        if self._status == "error":
            return tr("Не удалось проверить обновления")
        return tr("Проверить обновления")

    def check(self) -> None:
        if self._status == "checking":
            return
        self._status = "checking"
        self.changed.emit()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self) -> None:
        try:
            data = self._fetch()
            tag = str(data.get("tag_name") or "").lstrip("v")
            url = str(data.get("html_url") or "")
            current = parse_version(APP_VERSION)
            latest = parse_version(tag)
            if latest is None:
                self._status = "error"
            elif current is None or compare_versions(latest, current) > 0:
                self._latest, self._url, self._status = tag, url, "available"
            else:
                self._latest, self._url, self._status = tag, url, "none"
        except Exception:
            self._status = "error"
        finally:
            self.changed.emit()

    def wait(self, timeout: float = 5.0) -> None:
        thread = self._thread
        if thread is not None:
            thread.join(timeout)
