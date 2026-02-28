from pipeline.llm_router import get_llm, LLMTask

def test_prompt_generator_returns_claude_sonnet():
    llm = get_llm(LLMTask.PROMPT_GENERATOR)
    assert "claude-sonnet" in llm.model

def test_prompt_guard_returns_claude_haiku():
    llm = get_llm(LLMTask.PROMPT_GUARD)
    assert "haiku" in llm.model

def test_metadata_generator_returns_claude_haiku():
    llm = get_llm(LLMTask.METADATA_GENERATOR)
    assert "haiku" in llm.model
