import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from pipeline.state import get_initial_state
from pipeline.nodes.prompt_guard import prompt_guard_node

@pytest.mark.asyncio
async def test_guard_passes_clean_prompt():
    state = get_initial_state()
    state["raw_prompt"] = "Abstract blue geometric pattern on white background"
    result = await prompt_guard_node(state)
    assert result["prompt_violations"] == []
    assert result["guarded_prompt"] == "Abstract blue geometric pattern on white background"

@pytest.mark.asyncio
async def test_guard_rewrites_violating_prompt():
    state = get_initial_state()
    state["raw_prompt"] = "Portrait of Van Gogh in a field"
    mock_llm = MagicMock()
    mock_llm.ainvoke = AsyncMock(return_value=MagicMock(
        content="Portrait of an elderly artist in a sunny field"
    ))
    with patch("pipeline.nodes.prompt_guard.get_llm", return_value=mock_llm):
        result = await prompt_guard_node(state)
    assert len(result["prompt_violations"]) > 0
    assert "Van Gogh" not in result["guarded_prompt"]
