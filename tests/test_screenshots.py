from pathlib import Path

from PySide6.QtGui import QColor, QImage

from tools.compare_screenshots import compare, diff_ratio


def _img(color: str, size=(8, 8)) -> QImage:
    img = QImage(size[0], size[1], QImage.Format_RGB32)
    img.fill(QColor(color))
    return img


def test_identical_images():
    assert diff_ratio(_img("#102030"), _img("#102030")) == 0.0


def test_different_images():
    assert diff_ratio(_img("#102030"), _img("#ffffff")) == 1.0


def test_size_mismatch():
    assert diff_ratio(_img("#000000", (8, 8)), _img("#000000", (8, 9))) == 1.0


def test_compare_directories(tmp_path):
    baseline = tmp_path / "baseline"
    current = tmp_path / "current"
    baseline.mkdir(); current.mkdir()
    _img("#112233").save(str(baseline / "a.png"))
    _img("#112233").save(str(current / "a.png"))
    failures, _ = compare(baseline, current, threshold=0.1)
    assert failures == []

    _img("#ffffff").save(str(current / "a.png"))
    failures, _ = compare(baseline, current, threshold=0.1)
    assert failures and "a.png" in failures[0]
