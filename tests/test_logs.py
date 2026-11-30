import logging

from senor.backend.logs import Logs
from senor.backend.logging_setup import log_path, setup_logging


def _write(lines):
    path = log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_missing_file_is_empty(config_dir):
    logs = Logs()
    assert "не найден" in logs.content
    assert logs.totalLines == 0


def test_reads_tail_and_filters_by_level(config_dir):
    _write(
        [
            "2026-11-30 10:00:00,000 INFO senor.app: старт",
            "2026-11-30 10:00:01,000 WARNING senor.app: сеть",
            "2026-11-30 10:00:02,000 ERROR senor.app: сбой",
        ]
    )
    logs = Logs()
    assert logs.totalLines == 3
    assert "сбой" in logs.content

    logs.level = "ERROR"
    assert logs.lineCount == 1
    assert "сбой" in logs.content

    logs.level = "all"
    logs.filterText = "сеть"
    assert logs.lineCount == 1
    assert "сеть" in logs.content

    logs.filterText = ""
    assert logs.lineCount == 3


def test_clear(config_dir):
    _write(["строка"])
    logs = Logs()
    assert logs.clear() is True
    assert logs.totalLines == 0


def test_refresh_emits(config_dir, app):
    logs = Logs()
    seen = []
    logs.changed.connect(lambda: seen.append(True))
    logs.refresh()
    assert seen
