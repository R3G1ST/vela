from senor.backend.psn import PsnAccount


def test_empty_by_default(config_dir):
    psn = PsnAccount()
    assert psn.hasToken is False
    assert psn.statusLabel == "Не подключено"
    assert psn.accountId == "—"


def test_set_and_clear(config_dir):
    psn = PsnAccount()
    psn.set_token("abcdefghijklmnop", "aWQ6MTIz")
    assert psn.hasToken is True
    assert psn.tokenPreview == "abcd…mnop"
    assert psn.accountId.startswith("aWQ6")

    reloaded = PsnAccount()
    assert reloaded.hasToken is True
    assert reloaded.statusLabel.startswith("Токен обновлён")

    psn.clear()
    assert psn.hasToken is False
    assert PsnAccount().hasToken is False


def test_account_id_encoding():
    encoded = PsnAccount.encode_account_id("123456789")
    import base64

    assert base64.b64decode(encoded).decode() == "id:123456789"
