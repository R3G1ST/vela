import xml.etree.ElementTree as ET

from tools.check_translations import placeholders, validate


def test_catalog_is_valid():
    errors, _warnings = validate()
    assert errors == []


def test_placeholders_detected():
    assert placeholders("Строк: %1 из %2") == {"%1", "%2"}
    assert placeholders("без подстановок") == set()


def test_validate_reports_placeholder_mismatch(tmp_path):
    ts = tmp_path / "bad.ts"
    ts.write_text(
        """<?xml version="1.0" encoding="utf-8"?>
<TS version="2.1" language="en_US">
 <context><name>X</name>
  <message><source>Найдено: %1</source><translation>Found</translation></message>
 </context>
</TS>""",
        encoding="utf-8",
    )
    errors, _ = validate(ts)
    assert any("плейсхолдер" in e for e in errors)


def test_validate_reports_empty(tmp_path):
    ts = tmp_path / "empty.ts"
    ts.write_text(
        """<?xml version="1.0" encoding="utf-8"?>
<TS version="2.1" language="en_US">
 <context><name>X</name>
  <message><source>Текст</source><translation></translation></message>
 </context>
</TS>""",
        encoding="utf-8",
    )
    errors, _ = validate(ts)
    assert any("пустой" in e for e in errors)
