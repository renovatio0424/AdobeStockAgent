import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from pipeline.state import get_initial_state
from pipeline.nodes.prompt_generator import prompt_generator_node

@pytest.mark.asyncio
async def test_prompt_generator_volume_track():
    state = get_initial_state(track="volume", category_hint="abstract patterns")
    mock_llm = MagicMock()
    mock_llm.ainvoke = AsyncMock(return_value=MagicMock(
        content="Abstract blue and gold geometric pattern on white background"
    ))
    with patch("pipeline.nodes.prompt_generator.get_llm", return_value=mock_llm):
        result = await prompt_generator_node(state)
    assert result["raw_prompt"] != ""
    assert len(result["raw_prompt"]) > 10

@pytest.mark.asyncio
async def test_prompt_generator_premium_track_uses_trend_keywords():
    state = get_initial_state(track="premium", category_hint="tech concept")
    state["trend_keywords"] = ["AI chip", "quantum computing", "neural interface"]
    mock_llm = MagicMock()
    mock_llm.ainvoke = AsyncMock(return_value=MagicMock(
        content="Futuristic quantum computing processor with glowing neural connections"
    ))
    with patch("pipeline.nodes.prompt_generator.get_llm", return_value=mock_llm):
        result = await prompt_generator_node(state)
    assert result["raw_prompt"] != ""
