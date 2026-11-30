from vela.backend.app import AppController


def test_refresh_updates_tokens(config_dir, app, monkeypatch):
    controller = AppController()
    controller.psn.set_token("oldtoken123", "acc", "refresh-1")

    monkeypatch.setattr(
        "vela.backend.psn_login.refresh_access_token",
        lambda token: {"access_token": "newtoken456", "refresh_token": "refresh-2", "expires_in": 100},
    )
    controller.refreshPsn()
    controller.waitPsn(4.0)
    from PySide6.QtCore import QCoreApplication

    QCoreApplication.processEvents()

    assert controller.psn.tokenPreview == "newt…n456"
    assert controller.psn.refreshToken == "refresh-2"
    assert controller.psnRefreshing is False


def test_refresh_requires_token(config_dir, app):
    controller = AppController()
    toasts = []
    controller.toast.connect(toasts.append)
    controller.refreshPsn()
    assert toasts and "токен" in toasts[0]
