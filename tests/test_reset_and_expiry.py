from vela.backend.app import AppController
from vela.backend.psn import PsnAccount
from vela.backend.settings import Settings


def test_reset_restores_defaults(config_dir):
    settings = Settings()
    settings.bitrate = 80
    settings.theme = "light"
    settings.language = "en"
    settings.reset()
    assert settings.bitrate == 35
    assert settings.theme == "dark"
    assert settings.language == "system"
    assert Settings().theme == "dark"


def test_controller_reset_toast(config_dir, app):
    controller = AppController()
    controller.settings.bitrate = 90
    toasts = []
    controller.toast.connect(toasts.append)
    controller.resetSettings()
    assert controller.settings.bitrate == 35
    assert toasts and "Настройки" in toasts[0]


def test_token_expiry_saved(config_dir):
    psn = PsnAccount()
    psn.set_token("tok", "acc", "ref", expires_in=3600)
    assert psn.expiresAt > 0
    reloaded = PsnAccount()
    assert reloaded.expiresAt > 0


def test_manual_token_has_unknown_expiry(config_dir):
    psn = PsnAccount()
    psn.set_token("tok", "acc")
    assert psn.expiresAt == 0
