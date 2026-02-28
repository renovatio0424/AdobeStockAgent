import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from pipeline.state import get_initial_state
from pipeline.nodes.metadata_generator import metadata_generator_node

@pytest.mark.asyncio
async def test_metadata_generator_returns_required_fields():
    state = get_initial_state()
    state["guarded_prompt"] = "Abstract blue geometric pattern on white background"
    mock_response = '{"title": "Blue Geometric Pattern", "keywords": ["abstract", "blue", "geometric"], "category": "Backgrounds"}'
    mock_llm = MagicMock()
    mock_llm.ainvoke = AsyncMock(return_value=MagicMock(content=mock_response))
    with patch("pipeline.nodes.metadata_generator.get_llm", return_value=mock_llm):
        result = await metadata_generator_node(state)
    assert result["title"] != ""
    assert len(result["keywords"]) > 0
    assert result["is_ai_generated"] is True

@pytest.mark.asyncio
async def test_metadata_generator_handles_invalid_json():
    state = get_initial_state()
    state["guarded_prompt"] = "Abstract pattern test"
    mock_llm = MagicMock()
    mock_llm.ainvoke = AsyncMock(return_value=MagicMock(content="not valid json"))
    with patch("pipeline.nodes.metadata_generator.get_llm", return_value=mock_llm):
        result = await metadata_generator_node(state)
    assert result["title"] != ""  # 폴백 동작
    assert result["is_ai_generated"] is True
