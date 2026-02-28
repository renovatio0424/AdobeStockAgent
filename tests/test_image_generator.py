import pytest
from unittest.mock import patch
from pipeline.state import get_initial_state
from pipeline.nodes.image_generator import image_generator_node

@pytest.mark.asyncio
async def test_image_generator_saves_path():
    state = get_initial_state()
    state["guarded_prompt"] = "Abstract blue geometric pattern"
    with patch("pipeline.nodes.image_generator.generate_image", return_value="/tmp/test.png"):
        result = await image_generator_node(state)
    assert result["image_path"] == "/tmp/test.png"
    assert result["error"] is None

@pytest.mark.asyncio
async def test_image_generator_sets_error_on_failure():
    state = get_initial_state()
    state["guarded_prompt"] = "Abstract pattern"
    with patch("pipeline.nodes.image_generator.generate_image", side_effect=Exception("API error")):
        result = await image_generator_node(state)
    assert result["error"] is not None
    assert "API error" in result["error"]
