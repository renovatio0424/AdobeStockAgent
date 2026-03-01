import io
from unittest.mock import patch, MagicMock

from PIL import Image
from tools.flux_api import generate_image

def test_generate_image_returns_path(tmp_path):
    mock_output = ["https://example.com/image.png"]
    buffer = io.BytesIO()
    Image.new("RGB", (10, 10), color="white").save(buffer, format="JPEG")
    mock_image_bytes = buffer.getvalue()

    with patch("replicate.run", return_value=mock_output), \
         patch("requests.get") as mock_get:
        mock_get.return_value = MagicMock(content=mock_image_bytes, status_code=200)
        result = generate_image(
            prompt="Abstract blue geometric pattern",
            output_dir=str(tmp_path),
        )
    assert result.endswith(".jpg")
    assert "generated_" in result

def test_generate_image_raises_on_empty_output():
    with patch("replicate.run", return_value=[]):
        try:
            generate_image("test prompt", output_dir="/tmp")
            assert False, "Should have raised"
        except ValueError as e:
            assert "empty" in str(e).lower()
