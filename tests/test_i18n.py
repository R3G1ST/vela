from PySide6.QtCore import QCoreApplication

from senor import i18n
from senor.app import create_engine
from senor.backend.app import AppController


def test_resolve_language():
    assert i18n.resolve_language("ru") == "ru"
    assert i18n.resolve_language("en") == "en"
    assert i18n.resolve_language("system") in ("ru", "en")


def test_catalog_loads_and_translates(config_dir, app):
    translator = i18n.install(app, "en")
    assert translator is not None
    assert QCoreApplication.translate("SettingsPage", "Настройки") == "Settings"
    assert QCoreApplication.translate("backend", "Консоли не найдены") == "No consoles found"

    i18n.install(app, "ru")
    assert QCoreApplication.translate("SettingsPage", "Настройки") == "Настройки"


def test_switch_language_with_engine(config_dir, app):
    controller = AppController()
    engine = create_engine(controller)
    assert engine.rootObjects()

    controller.setLanguage("en")
    QCoreApplication.processEvents()
    assert controller.settings.language == "en"
    assert QCoreApplication.translate("LogsPage", "Логи") == "Logs"

    controller.setLanguage("ru")
    QCoreApplication.processEvents()
    assert QCoreApplication.translate("LogsPage", "Логи") == "Логи"
