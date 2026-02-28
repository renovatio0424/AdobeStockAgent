import pytest
from PIL import Image
from tools.image_utils import check_resolution, get_megapixels

def test_check_resolution_passes_4mp(tmp_path):
    img = Image.new("RGB", (2048, 2048))
    path = str(tmp_path / "test.png")
    img.save(path)
    result = check_resolution(path)
    assert result["passed"] is True
    assert result["megapixels"] >= 4.0

def test_check_resolution_fails_below_4mp(tmp_path):
    img = Image.new("RGB", (1000, 1000))
    path = str(tmp_path / "small.png")
    img.save(path)
    result = check_resolution(path)
    assert result["passed"] is False
    assert "해상도 부족" in result["issue"]

def test_get_megapixels():
    assert get_megapixels(2048, 2048) == pytest.approx(4.19, abs=0.01)
