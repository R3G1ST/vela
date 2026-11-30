from vela.backend.updates import UpdateChecker


def test_available_update(config_dir, app):
    checker = UpdateChecker(lambda: {"tag_name": "v9.9.9", "html_url": "https://example.com"})
    checker.check()
    checker.wait(2.0)
    assert checker.status == "available"
    assert checker.latestVersion == "9.9.9"
    assert "9.9.9" in checker.statusText


def test_up_to_date(config_dir, app):
    checker = UpdateChecker(lambda: {"tag_name": "v0.0.1", "html_url": ""})
    checker._run()
    assert checker.status == "none"


def test_error_is_reported(config_dir, app):
    def boom():
        raise OSError("no network")

    checker = UpdateChecker(boom)
    checker._run()
    assert checker.status == "error"


def test_checking_state(config_dir, app):
    checker = UpdateChecker(lambda: {"tag_name": "v9.9.9"})
    assert checker.status == "idle"
    checker.check()
    checker.wait(2.0)
    assert checker.status in ("available", "none")
