import logging

from senor.backend import logging_setup


def test_log_file_created(config_dir):
    logger = logging_setup.setup_logging()
    logger.info("проверка записи")
    path = logging_setup.log_path()
    assert path.exists()
    content = path.read_text(encoding="utf-8")
    assert "проверка записи" in content
    assert "INFO" in content


def test_rotation_settings(config_dir):
    logger = logging_setup.setup_logging()
    handlers = [h for h in logger.handlers if isinstance(h, logging.handlers.RotatingFileHandler)]
    assert handlers, "нет RotatingFileHandler"
    handler = handlers[0]
    assert handler.maxBytes == logging_setup.MAX_BYTES
    assert handler.backupCount == logging_setup.BACKUP_COUNT


def test_reconfigure_changes_path(config_dir, tmp_path, monkeypatch):
    logging_setup.setup_logging()
    first = logging_setup.log_path()
    monkeypatch.setenv("SENOR_CONFIG_DIR", str(tmp_path / "other"))
    logging_setup.setup_logging()
    second = logging_setup.log_path()
    assert first != second
    logging_setup.get_logger("senor.test").info("второй каталог")
    assert "второй каталог" in second.read_text(encoding="utf-8")
