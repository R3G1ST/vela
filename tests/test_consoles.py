from senor.backend.consoles import ConsoleListModel


def test_add_select_and_persist(config_dir):
    model = ConsoleListModel()
    assert model.count == 0
    item = model.add("Гостиная", "PS5", "192.168.1.42")
    assert model.count == 1
    assert model.current is item
    assert model.currentIndex == 0
    assert item.statusLabel == "Неизвестно"

    model.at(0).set_status("online")
    assert model.at(0).online is True
    assert model.at(0).statusLabel == "В сети"

    # перезагрузка из того же каталога
    again = ConsoleListModel()
    assert again.count == 1
    assert again.at(0).name == "Гостиная"
    assert again.at(0).address == "192.168.1.42"
    assert again.at(0).status == "online"


def test_remove_updates_current(config_dir):
    model = ConsoleListModel()
    model.add("A", "PS5", "192.168.1.10")
    model.add("B", "PS4", "192.168.1.11")
    model.select(1)
    assert model.current.name == "B"

    model.remove_at(1)
    assert model.count == 1
    assert model.currentIndex == 0
    assert model.current.name == "A"


def test_select_id(config_dir):
    model = ConsoleListModel()
    a = model.add("A", "PS5", "10.0.0.1")
    model.add("B", "PS4", "10.0.0.2")
    model.select(1)
    model.select_id(a.id)
    assert model.current.name == "A"
