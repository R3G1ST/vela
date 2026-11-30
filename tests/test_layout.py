from PySide6.QtCore import QCoreApplication

from tools.check_layout import PAGES, overflowing_texts
from vela.app import create_engine
from vela.backend.app import AppController


def test_no_text_overflow_at_1280x800(config_dir, app):
    controller = AppController()
    controller.addConsole("PlayStation 5", "PS5", "192.168.1.42")
    engine = create_engine(controller)
    window = engine.rootObjects()[0]
    window.resize(1280, 800)
    QCoreApplication.processEvents()

    for page in PAGES:
        window.setProperty("page", page)
        QCoreApplication.processEvents()
        assert overflowing_texts(window) == [], f"переполнение на экране {page}"
