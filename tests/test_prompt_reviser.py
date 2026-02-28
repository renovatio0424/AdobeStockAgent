import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from pipeline.state import get_initial_state
from pipeline.nodes.prompt_reviser import prompt_reviser_node

@pytest.mark.asyncio
async def test_reviser_applies_feedback():
    state = get_initial_state()
    state["guarded_prompt"] = "Abstract blue geometric pattern"
    state["feedback"] = "색상을 더 따뜻하게, 금색과 주황색 계열로"
    state["regeneration_count"] = 0
    mock_llm = MagicMock()
    mock_llm.ainvoke = AsyncMock(return_value=MagicMock(
        content="Abstract warm geometric pattern with gold and orange tones"
    ))
    with patch("pipeline.nodes.prompt_reviser.get_llm", return_value=mock_llm):
        result = await prompt_reviser_node(state)
    assert result["revised_prompt"] != ""
    assert result["regeneration_count"] == 1
    assert len(result["revision_history"]) == 1

@pytest.mark.asyncio
async def test_reviser_increments_count():
    state = get_initial_state()
    state["guarded_prompt"] = "Abstract pattern"
    state["feedback"] = "더 복잡하게"
    state["regeneration_count"] = 2
    mock_llm = MagicMock()
    mock_llm.ainvoke = AsyncMock(return_value=MagicMock(content="Complex abstract pattern"))
    with patch("pipeline.nodes.prompt_reviser.get_llm", return_value=mock_llm):
        result = await prompt_reviser_node(state)
    assert result["regeneration_count"] == 3
