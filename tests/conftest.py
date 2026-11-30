import os
import pathlib
import sys
import tempfile

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")


@pytest.fixture()
def config_dir(monkeypatch):
    path = tempfile.mkdtemp(prefix="vela-test-")
    monkeypatch.setenv("VELA_CONFIG_DIR", path)
    return pathlib.Path(path)


@pytest.fixture(autouse=True)
def isolate_chiaki_config(monkeypatch):
    """Тесты не должны читать настоящую конфигурацию chiaki пользователя."""
    import tempfile

    monkeypatch.setenv(
        "VELA_CHIAKI_CONFIG", str(pathlib.Path(tempfile.mkdtemp()) / "none.conf")
    )


@pytest.fixture(autouse=True)
def reset_language():
    """Возвращает язык в исходный после каждого теста."""
    yield
    from PySide6.QtCore import QCoreApplication

    instance = QCoreApplication.instance()
    if instance is not None:
        from vela import i18n

        i18n.install(instance, "ru")


@pytest.fixture()
def app():
    from PySide6.QtGui import QGuiApplication

    instance = QGuiApplication.instance()
    if instance is None:
        instance = QGuiApplication(sys.argv)
    return instance
