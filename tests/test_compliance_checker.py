import pytest
from PIL import Image
from unittest.mock import patch, AsyncMock, MagicMock
from pipeline.state import get_initial_state
from pipeline.nodes.compliance_checker import compliance_checker_node

@pytest.mark.asyncio
async def test_compliance_passes_4mp_image(tmp_path):
    img = Image.new("RGB", (2048, 2048))
    path = str(tmp_path / "test.png")
    img.save(path)
    state = get_initial_state()
    state["image_path"] = path
    mock_llm = MagicMock()
    mock_llm.ainvoke = AsyncMock(return_value=MagicMock(content="PASS"))
    with patch("pipeline.nodes.compliance_checker.get_llm", return_value=mock_llm):
        result = await compliance_checker_node(state)
    assert result["compliance_passed"] is True
    assert result["image_resolution"] == (2048, 2048)

@pytest.mark.asyncio
async def test_compliance_fails_low_resolution(tmp_path):
    img = Image.new("RGB", (800, 600))
    path = str(tmp_path / "small.png")
    img.save(path)
    state = get_initial_state()
    state["image_path"] = path
    result = await compliance_checker_node(state)
    assert result["compliance_passed"] is False
    assert len(result["compliance_issues"]) > 0
