"""Контроллер приложения: связывает QML с моделями и сервисами."""
from __future__ import annotations

import threading
import time

from PySide6.QtCore import Property, QCoreApplication, QObject, QTimer, Signal, Slot

from . import chiaki_import
from .consoles import ConsoleListModel, is_valid_address
from .diagnostics import Diagnostics
from .discovery import Discovery
from .launcher import Launcher
from .logs import Logs
from .controllers import ControllersInfo
from .updates import UpdateChecker
from ..version import APP_VERSION
from .logging_setup import get_logger
from .. import i18n
from .psn import PsnAccount
from .settings import Settings

class AppController(QObject):
    toast = Signal(str)
    streamRequested = Signal()
    consoleSelected = Signal(int)
    psnRefreshed = Signal(str, str, int)
    psnRefreshFailed = Signal(str)
    psnBusyChanged = Signal()
    networkReported = Signal(str)
    streamStarted = Signal()
    streamFinished = Signal(int)
    wakeFinished = Signal(str, bool)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._consoles = ConsoleListModel(self)
        self._settings = Settings(self)
        self._discovery = Discovery(self)
        self._psn = PsnAccount(self)
        self._launcher = Launcher(self._settings, self)
        self._diagnostics = Diagnostics(self)
        self._logs = Logs(self)
        self._updates = UpdateChecker(parent=self)
        self._controllers = ControllersInfo(self)
        self._log = get_logger("vela.app")
        self._engine = None
        self._psn_busy = False
        self._pending_play = False
        self._pending_wake_id = ""
        self._stream_started_at = 0.0
        self._auto_scan = QTimer(self)
        self._auto_scan.setInterval(120_000)
        self._auto_scan.timeout.connect(self._auto_scan_tick)
        self._auto_scan.start()
        self._psn_thread = None
        self.psnRefreshed.connect(self._apply_psn_refresh)
        self.psnRefreshFailed.connect(self._fail_psn_refresh)

        if self._settings.lastConsole:
            self._consoles.select_id(self._settings.lastConsole)

        self._consoles.remove_demo()
        self._import_chiaki_hosts(quiet=True)
        if any(
            not (self._consoles.at(row).address if self._consoles.at(row) else True)
            for row in range(self._consoles.count)
        ):
            QTimer.singleShot(600, self.scan)

        self._discovery.finished.connect(self._on_discovery_finished)
        self._discovery.cancelled.connect(lambda: self.toast.emit(QCoreApplication.translate("backend", 'Поиск отменён')))
        self._launcher.failed.connect(self.toast.emit)
        self._launcher.launched.connect(self.toast.emit)
        self._launcher.streamFinished.connect(self._on_stream_finished)
        self._launcher.streamFinished.connect(self.streamFinished.emit)
        self.wakeFinished.connect(self._on_wake_finished)
        # Тихо подхватываем токен PSN из chiaki-ng при первом запуске.
        if not self._psn.hasToken:
            self._import_psn(quiet=True)

    # --- свойства --------------------------------------------------------
    @Property(QObject, constant=True)
    def consoles(self) -> ConsoleListModel:
        return self._consoles

    @Property(QObject, constant=True)
    def settings(self) -> Settings:
        return self._settings

    @Property(QObject, constant=True)
    def discovery(self) -> Discovery:
        return self._discovery

    @Property(QObject, constant=True)
    def psn(self) -> PsnAccount:
        return self._psn

    @Property(QObject, constant=True)
    def launcher(self) -> Launcher:
        return self._launcher

    @Property(QObject, constant=True)
    def diagnostics(self) -> Diagnostics:
        return self._diagnostics

    @Property(QObject, constant=True)
    def logs(self) -> Logs:
        return self._logs

    @Property(QObject, constant=True)
    def updates(self) -> UpdateChecker:
        return self._updates

    @Property(QObject, constant=True)
    def controllers(self) -> ControllersInfo:
        return self._controllers

    @Property(str, constant=True)
    def version(self) -> str:
        return APP_VERSION

    @Property(bool, notify=streamRequested)
    def coreAvailable(self) -> bool:
        return self._launcher.available

    def attach_engine(self, engine) -> None:
        self._engine = engine

    @Slot(str)
    def setLanguage(self, code: str) -> None:
        self._settings.language = code
        app = QCoreApplication.instance()
        language = i18n.resolve_language(code)
        i18n.install(app, language)
        self._log.info("язык интерфейса: %s", language)
        if self._engine is not None:
            self._engine.retranslate()

    # --- действия --------------------------------------------------------
    def _import_chiaki_hosts(self, quiet: bool = False) -> int:
        hosts, path = chiaki_import.load_hosts()
        if path is None or not hosts:
            return 0
        existing_macs = {
            (self._consoles.at(row).mac or "").lower()
            for row in range(self._consoles.count)
            if self._consoles.at(row)
        }
        existing_names = {
            (self._consoles.at(row).chiakiName or "").lower()
            for row in range(self._consoles.count)
            if self._consoles.at(row)
        }
        added = 0
        for host in hosts:
            name = (host.get("name") or "").strip()
            mac = (host.get("mac") or "").lower()
            if not name:
                continue
            if (mac and mac in existing_macs) or name.lower() in existing_names:
                continue
            self._consoles.add(
                name,
                host.get("model") or "PS5",
                host.get("address") or "",
                host.get("status") or "unknown",
                chiaki_name=name,
                mac=mac,
                regist_key=host.get("regist_key") or "",
                save=False,
            )
            existing_names.add(name.lower())
            if mac:
                existing_macs.add(mac)
            added += 1
        if added:
            self._consoles._save()
            self._log.info("импортировано консолей из chiaki: %s", added)
            if not quiet:
                self.toast.emit(f"Импортировано консолей: {added}")
        return added

    @Slot(str, str, str, str, result=bool)
    def addConsole(self, name: str, model_name: str, address: str, chiaki_name: str = "") -> bool:
        name = name.strip()
        address = address.strip()
        if not name:
            self.toast.emit(QCoreApplication.translate("backend", 'Укажите название консоли'))
            return False
        if not is_valid_address(address):
            self.toast.emit(QCoreApplication.translate("backend", 'Некорректный адрес: нужен IP или имя хоста'))
            return False
        normalized = address.lower()
        if normalized:
            for row in range(self._consoles.count):
                existing = self._consoles.at(row)
                if existing and existing.address.strip().lower() == normalized:
                    self.toast.emit(QCoreApplication.translate("backend", 'Консоль с адресом %1 уже добавлена').replace("%1", address))
                    return False
        item = self._consoles.add(name, model_name or "PS5", address, chiaki_name=chiaki_name)
        self._log.info("добавлена консоль %r (%s, %s)", name, model_name, address)
        self.toast.emit(QCoreApplication.translate("backend", 'Консоль «%1» добавлена').replace("%1", name))
        self._settings.save()
        return bool(item)

    @Slot(int)
    def removeConsole(self, row: int) -> None:
        item = self._consoles.at(row)
        self._consoles.remove_at(row)
        self._log.info("удалена консоль row=%s", row)
        if item:
            self.toast.emit(QCoreApplication.translate("backend", 'Консоль «%1» удалена').replace("%1", item.name))

    @Slot(int, str, str, str, result=bool)
    def editConsole(self, row: int, name: str, address: str, chiaki_name: str) -> bool:
        if not is_valid_address(address):
            self.toast.emit("Некорректный адрес: нужен IP или имя хоста")
            return False
        ok = self._consoles.update_console(row, name, address, chiaki_name)
        if ok:
            self.toast.emit("Консоль обновлена")
        return ok

    @Slot(int)
    def selectConsole(self, row: int) -> None:
        self._consoles.select(row)
        self.consoleSelected.emit(row)

    @Slot(int)
    def wakeConsole(self, row: int) -> None:
        item = self._consoles.at(row)
        if item is None:
            return
        if item.status == "online":
            self.toast.emit(QCoreApplication.translate("backend", 'Консоль уже в сети'))
            return
        item.set_status("standby")
        self.toast.emit(QCoreApplication.translate("backend", 'Отправка пакета пробуждения для «%1»…').replace("%1", item.name))

        def mark_online() -> None:
            item.set_status("online")
            self.toast.emit(QCoreApplication.translate("backend", '«%1» в сети').replace("%1", item.name))

        QTimer.singleShot(1400, mark_online)

    @Slot()
    def play(self) -> None:
        item = self._consoles.current
        if item is None:
            self.toast.emit(QCoreApplication.translate("backend", 'Добавьте консоль, чтобы начать'))
            return
        if item.status != "online" and item.registKey and item.address:
            self._pending_wake_id = item.id
            self._log.info(
                "пробуждение: %s (%s), ключ %s, статус %s",
                item.name, item.address, item.registKey, item.status,
            )
            self.toast.emit("Бужу консоль…")
            threading.Thread(
                target=self._wake_worker,
                args=(item.id, item.address, item.registKey),
                daemon=True,
            ).start()
            return
        if not self._launcher.binary:
            self.toast.emit(QCoreApplication.translate("backend", 'Ядро chiaki-ng не найдено — демонстрационный режим'))
            self.streamRequested.emit()
            return
        if not item.address:
            if item.mac:
                self._pending_play = True
                self.toast.emit("Ищу консоль в сети…")
                self.scan()
            else:
                self.toast.emit(QCoreApplication.translate("backend", 'Укажите адрес консоли, чтобы запустить стрим'))
            return
        self._settings.lastConsole = item.id
        self._log.info("запуск стрима: %s (%s)", item.name, item.address)
        if self._launcher.launch(item):
            self._stream_started_at = time.monotonic()
            self.streamStarted.emit()

    @Slot()
    def scan(self) -> None:
        self._log.info("поиск консолей")
        self._discovery.scan()

    @Slot()
    def cancelScan(self) -> None:
        self._log.info("отмена поиска")
        self._discovery.cancel()

    def _on_discovery_finished(self, count: int, demo: bool) -> None:
        existing = {
            (self._consoles.at(row).address if self._consoles.at(row) else "")
            for row in range(self._consoles.count)
        }
        by_mac = {
            (self._consoles.at(row).mac or "").lower(): self._consoles.at(row)
            for row in range(self._consoles.count)
            if self._consoles.at(row) and self._consoles.at(row).mac
        }
        added = 0
        self._log.info("поиск завершён: найдено=%s demo=%s", count, demo)
        for entry in self._discovery.take_result():
            mac = (entry.get("mac") or "").replace(":", "").lower()
            if mac and mac in by_mac:
                item = by_mac[mac]
                item.update(address=entry.get("address", item.address), status=entry.get("status", item.status))
                existing.add(entry.get("address", ""))
                continue
            if entry.get("address") in existing:
                continue
            self._consoles.add(
                entry.get("name", "PlayStation"),
                entry.get("model", "PS5"),
                entry.get("address", ""),
                entry.get("status", "online"),
                demo=demo,
                save=False,
            )
            added += 1
        if added:
            self._consoles._save()
        if self._pending_play:
            self._pending_play = False
            current = self._consoles.current
            if current and current.address:
                QTimer.singleShot(0, self.play)
            else:
                self.toast.emit("Консоль не ответила. Проверьте, что она включена и в той же сети.")
                self.networkReported.emit(self.networkReport())
            return
        if count == 0:
            self.toast.emit(QCoreApplication.translate("backend", 'Консоли не найдены'))
        elif added:
            self.toast.emit(QCoreApplication.translate("backend", 'Добавлено консолей: %1').replace("%1", str(added)) + (QCoreApplication.translate("backend", ' (демо)') if demo else ""))
        else:
            self.toast.emit(QCoreApplication.translate("backend", 'Новых консолей не найдено'))

    @Slot(result=int)
    def importFromChiaki(self) -> int:
        hosts, path = chiaki_import.load_hosts()
        if path is None:
            self.toast.emit(QCoreApplication.translate("backend", 'Конфигурация chiaki-ng не найдена'))
            self._log.warning("импорт: конфигурация chiaki-ng не найдена")
            return 0

        existing_addresses = {
            (self._consoles.at(row).address or "").lower()
            for row in range(self._consoles.count)
            if self._consoles.at(row)
        }
        existing_names = {
            (self._consoles.at(row).name or "").lower()
            for row in range(self._consoles.count)
            if self._consoles.at(row)
        }
        added = 0
        for host in hosts:
            address = (host.get("address") or "").lower()
            name = (host.get("name") or "").lower()
            if address and address in existing_addresses:
                continue
            if not address and name in existing_names:
                continue
            self._consoles.add(
                host.get("name") or "PlayStation",
                host.get("model") or "PS5",
                host.get("address") or "",
                host.get("status") or "unknown",
                save=False,
            )
            existing_addresses.add(address)
            existing_names.add(name)
            added += 1
        if added:
            self._consoles._save()
        self._log.info("импорт из %s: добавлено %s", path, added)
        if added:
            self.toast.emit(QCoreApplication.translate("backend", 'Импортировано консолей: %1').replace("%1", str(added)))
        else:
            self.toast.emit(QCoreApplication.translate("backend", 'Новых консолей в конфигурации chiaki-ng нет'))
        return added

    def _import_psn(self, quiet: bool = False) -> bool:
        data, path = chiaki_import.load_psn()
        token = (data.get("token") or "").strip()
        if path is None or not token:
            if not quiet:
                self.toast.emit(QCoreApplication.translate("backend", 'В конфигурации chiaki-ng токен PSN не найден'))
            return False
        self._psn.set_token(token, data.get("account_id") or "")
        self._log.info("токен PSN импортирован из %s", path)
        if not quiet:
            self.toast.emit(QCoreApplication.translate("backend", 'Токен PSN импортирован из chiaki-ng'))
        return True

    @Slot(result=bool)
    def importPsnFromChiaki(self) -> bool:
        return self._import_psn(quiet=False)

    @Property(bool, notify=psnBusyChanged)
    def psnRefreshing(self) -> bool:
        return self._psn_busy

    @Slot()
    def refreshPsn(self) -> None:
        if self._psn_busy:
            return
        if not self._psn.hasToken:
            self.toast.emit("Сначала добавьте токен PSN")
            return
        token = self._psn.refreshToken
        if not token:
            self.toast.emit("Нет refresh_token — войдите в PSN заново")
            return
        self._psn_busy = True
        self.psnBusyChanged.emit()
        self._psn_thread = threading.Thread(target=self._refresh_psn_worker, args=(token,), daemon=True)
        self._psn_thread.start()

    def _refresh_psn_worker(self, token: str) -> None:
        try:
            from .psn_login import refresh_access_token

            data = refresh_access_token(token)
            self.psnRefreshed.emit(
                data.get("access_token", ""),
                data.get("refresh_token", ""),
                int(data.get("expires_in") or 0),
            )
        except Exception as exc:  # noqa: BLE001 - сообщаем пользователю текст
            self.psnRefreshFailed.emit(str(exc))

    @Slot(str, str, int)
    def _apply_psn_refresh(self, access_token: str, refresh_token: str, expires_in: int) -> None:
        self._psn.update_tokens(access_token, refresh_token, expires_in)
        self._psn_busy = False
        self.psnBusyChanged.emit()
        self._log.info("PSN: токен обновлён")
        self.toast.emit("Токен PSN обновлён")

    @Slot(str)
    def _fail_psn_refresh(self, message: str) -> None:
        self._psn_busy = False
        self.psnBusyChanged.emit()
        self._log.warning("PSN: не удалось обновить токен: %s", message)
        self.toast.emit(f"Не удалось обновить токен: {message}")

    def _on_stream_finished(self, code: int) -> None:
        """Короткий сеанс = консоль не ответила (например, была в режиме ожидания)."""
        started = self._stream_started_at
        self._stream_started_at = 0.0
        if not started:
            return
        duration = time.monotonic() - started
        self._log.info("стрим завершён: код %s, длительность %.1f с", code, duration)
        if duration >= 10.0:
            return
        item = self._consoles.current
        if item is None:
            return
        item.set_status("standby")
        if item.registKey and item.address:
            self.toast.emit(
                "Консоль не ответила. Нажмите Play ещё раз — Vela разбудит её и подключится."
            )
        else:
            self.toast.emit(
                "Консоль не ответила. Проверьте, что она включена и в той же сети."
            )

    def _wake_worker(self, console_id: str, address: str, regist_key: str) -> None:
        from .discovery import send_wakeup, wait_ready

        self._log = get_logger("vela.app")
        try:
            send_wakeup(address, regist_key)
            self._log.info("wake отправлен на %s", address)
            ok = wait_ready(address, timeout=25.0)
            self._log.info("wake результат для %s: %s", address, ok)
        except Exception as exc:  # noqa: BLE001
            self._log.warning("wake ошибка: %s", exc)
            ok = False
        self.wakeFinished.emit(console_id, ok)

    @Slot(str, bool)
    def _on_wake_finished(self, console_id: str, ok: bool) -> None:
        item = None
        for row in range(self._consoles.count):
            candidate = self._consoles.at(row)
            if candidate and candidate.id == console_id:
                item = candidate
                break
        if item is None:
            return
        if ok:
            item.set_status("online")
            if getattr(self, "_pending_wake_id", "") == console_id:
                self._pending_wake_id = ""
                self.play()
        else:
            item.set_status("standby")
            self._pending_wake_id = ""
            self.toast.emit("Консоль не проснулась. Включите её вручную или проверьте сеть.")

    def _auto_scan_tick(self) -> None:
        if self._discovery.busy:
            return
        missing = any(
            not (self._consoles.at(row).address if self._consoles.at(row) else True)
            for row in range(self._consoles.count)
        )
        if missing:
            self._discovery.scan()

    def waitPsn(self, timeout: float = 5.0) -> None:
        if self._psn_thread is not None:
            self._psn_thread.join(timeout)

    @Slot()
    def openPsnLogin(self) -> None:
        try:
            from .psn_login import PsnLoginDialog
            from PySide6.QtWidgets import QDialog
        except Exception as exc:  # pragma: no cover - зависит от окружения
            self._log.error("PSN login недоступен: %s", exc)
            self.toast.emit("Встроенный вход недоступен — вставьте токен вручную")
            return

        dialog = PsnLoginDialog()
        if dialog.exec() == QDialog.Accepted and dialog.result:
            data = dialog.result
            self._psn.set_token(
                data.get("access_token", ""),
                data.get("account_id", ""),
                data.get("refresh_token", ""),
                int(data.get("expires_in") or 0),
            )
            self._log.info("PSN: вход выполнен")
            self.toast.emit("Аккаунт PSN подключён")

    @Slot(result=str)
    def networkReport(self) -> str:
        from .netcheck import build_report

        report = build_report(self._consoles)
        if "ЗАБЛОКИРОВАН macOS" in report:
            report += (
                "\n\nВАЖНО: macOS не даёт Vela доступ к локальной сети.\n"
                "Откройте Системные настройки → Конфиденциальность и безопасность → "
                "Локальная сеть и включите Vela, затем перезапустите приложение."
            )
        return report

    @Slot(result=str)
    def exportDiagnostics(self) -> str:
        path = self._diagnostics.exportArchive()
        self.toast.emit(f"Отчёт сохранён: {path}")
        self._log.info("диагностика экспортирована: %s", path)
        return path

    @Slot()
    def openLocalNetworkSettings(self) -> None:
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices

        QDesktopServices.openUrl(
            QUrl("x-apple.systempreferences:com.apple.preference.security?Privacy_LocalNetwork")
        )

    @Slot()
    def openChiaki(self) -> None:
        binary = self._launcher.binary
        if not binary:
            self.toast.emit("chiaki-ng не найден")
            return
        import subprocess

        try:
            subprocess.Popen([binary])
            self.toast.emit("Открываю chiaki-ng")
        except OSError as exc:
            self.toast.emit(f"Не удалось открыть chiaki-ng: {exc}")

    @Slot()
    def resetSettings(self) -> None:
        self._settings.reset()
        self._log.info("настройки сброшены к значениям по умолчанию")
        self.toast.emit("Настройки сброшены")

    @Slot(str, str)
    def setPsnToken(self, token: str, account_id: str) -> None:
        self._psn.set_token(token, account_id)
        self.toast.emit(QCoreApplication.translate("backend", 'Токен PSN сохранён') if token.strip() else QCoreApplication.translate("backend", 'Токен PSN очищен'))

    @Slot()
    def clearPsn(self) -> None:
        self._psn.clear()
        self.toast.emit(QCoreApplication.translate("backend", 'Токен PSN удалён'))

    @Slot(result=str)
    def diagnosticsReport(self) -> str:
        return self._diagnostics.report
