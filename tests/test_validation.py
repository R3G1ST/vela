from vela.backend.app import AppController
from vela.backend.consoles import is_valid_address


def test_valid_addresses():
    assert is_valid_address("")
    assert is_valid_address("192.168.1.42")
    assert is_valid_address("ps5.local")
    assert is_valid_address("console-1.home.lan")


def test_invalid_addresses():
    assert not is_valid_address("999.999.1.1")
    assert not is_valid_address("bad address")
    assert not is_valid_address("a..b")
    assert not is_valid_address("-bad.host")


def test_controller_rejects_invalid_and_duplicates(config_dir, app):
    controller = AppController()
    assert controller.addConsole("PS5", "PS5", "999.1.1.1") is False
    assert controller.consoles.count == 0

    assert controller.addConsole("PS5", "PS5", "192.168.1.42") is True
    assert controller.addConsole("Вторая", "PS5", "192.168.1.42") is False
    assert controller.consoles.count == 1


def test_edit_console(config_dir, app):
    from vela.backend.app import AppController

    controller = AppController()
    controller.addConsole("PS5", "PS5", "")
    assert controller.consoles.at(0).address == ""
    assert controller.editConsole(0, "PS5-273", "192.168.1.42", "PS5-273") is True
    item = controller.consoles.at(0)
    assert item.name == "PS5-273"
    assert item.address == "192.168.1.42"
    assert item.chiakiName == "PS5-273"


def test_edit_console_rejects_bad_address(config_dir, app):
    from vela.backend.app import AppController

    controller = AppController()
    controller.addConsole("PS5", "PS5", "")
    assert controller.editConsole(0, "PS5", "999.1.1.1", "") is False
