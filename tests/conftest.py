import os
import pathlib
import sys
import tempfile

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")


@pytest.fixture()
def config_dir(monkeypatch):
    path = tempfile.mkdtemp(prefix="senor-test-")
    monkeypatch.setenv("SENOR_CONFIG_DIR", path)
    return pathlib.Path(path)


@pytest.fixture()
def app():
    from PySide6.QtGui import QGuiApplication

    instance = QGuiApplication.instance()
    if instance is None:
        instance = QGuiApplication(sys.argv)
    return instance
