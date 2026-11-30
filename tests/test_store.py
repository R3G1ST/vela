import json

from senor.backend.store import config_dir, load_json, save_json


def test_roundtrip(config_dir):
    save_json("x.json", {"a": 1})
    assert load_json("x.json", {}) == {"a": 1}


def test_missing_returns_default(config_dir):
    assert load_json("nope.json", []) == []


def test_corrupt_file_is_quarantined(config_dir):
    path = config_dir_dir = config_dir
    (config_dir_dir / "broken.json").write_text("{not json", encoding="utf-8")
    assert load_json("broken.json", {"ok": True}) == {"ok": True}
    assert not (config_dir_dir / "broken.json").exists()
    backups = list(config_dir_dir.glob("broken.json.corrupt-*"))
    assert len(backups) == 1
    assert backups[0].read_text(encoding="utf-8") == "{not json"


def test_wrong_type_is_quarantined(config_dir):
    (config_dir / "list.json").write_text(json.dumps({"a": 1}), encoding="utf-8")
    assert load_json("list.json", []) == []
    assert list(config_dir.glob("list.json.corrupt-*"))
