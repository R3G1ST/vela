from senor.backend.settings import Settings


def test_defaults(config_dir):
    settings = Settings()
    assert settings.preset == "balanced"
    assert settings.bitrate == 35
    assert settings.resolution == "1920x1080"
    assert settings.fps == 60
    assert settings.hdr is True


def test_persist_and_clamp(config_dir):
    settings = Settings()
    settings.bitrate = 500
    assert settings.bitrate == 100
    settings.bitrate = 1
    assert settings.bitrate == 5
    settings.fps = 77
    assert settings.fps == 60
    settings.fps = 30
    assert settings.fps == 30
    settings.resolution = "1280x720"
    settings.hdr = False

    reloaded = Settings()
    assert reloaded.bitrate == 5
    assert reloaded.fps == 30
    assert reloaded.resolution == "1280x720"
    assert reloaded.hdr is False


def test_unknown_key_ignored(config_dir):
    settings = Settings()
    settings.set("nope", 1)
    assert "nope" not in settings.as_dict()


def test_theme_setting(config_dir):
    settings = Settings()
    assert settings.theme == "dark"
    settings.theme = "light"
    assert settings.theme == "light"
    settings.theme = "oled"
    assert Settings().theme == "oled"
    settings.theme = "neon"
    assert settings.theme == "dark"
