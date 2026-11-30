from vela.backend.app import AppController
from vela.backend.settings import Settings


def test_create_and_switch_profiles(config_dir):
    settings = Settings()
    assert settings.currentProfile == "default"
    assert settings.profiles == ["default"]

    settings.bitrate = 60
    assert settings.createProfile("tv") is True
    assert settings.currentProfile == "tv"
    assert settings.profiles == ["default", "tv"]

    settings.bitrate = 20
    settings.switchProfile("default")
    assert settings.bitrate == 60
    settings.switchProfile("tv")
    assert settings.bitrate == 20

    # сохраняется между запусками
    assert Settings().currentProfile == "tv"
    assert Settings().bitrate == 20


def test_duplicate_profile_rejected(config_dir):
    settings = Settings()
    assert settings.createProfile("tv") is True
    assert settings.createProfile("tv") is False
    assert settings.createProfile("") is False


def test_switch_to_missing_ignored(config_dir):
    settings = Settings()
    settings.switchProfile("nope")
    assert settings.currentProfile == "default"


def test_last_console_is_selected_on_start(config_dir, app):
    first = AppController()
    first.addConsole("PS5", "PS5", "192.168.1.42")
    first.addConsole("PS4", "PS4", "192.168.1.57")
    first.selectConsole(1)
    first._settings.lastConsole = first.consoles.current.id

    again = AppController()
    assert again.consoles.current is not None
    assert again.consoles.current.name == "PS4"
