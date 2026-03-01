# pipeline/llm_router.py
from enum import Enum
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from config import ANTHROPIC_API_KEY, GOOGLE_API_KEY


class LLMTask(Enum):
    TREND_RESEARCHER = "trend_researcher"
    PROMPT_GENERATOR = "prompt_generator"
    PROMPT_GUARD = "prompt_guard"
    PROMPT_REVISER = "prompt_reviser"
    COMPLIANCE_CHECKER = "compliance_checker"
    METADATA_GENERATOR = "metadata_generator"


def _build_trend_researcher():
    if GOOGLE_API_KEY:
        return ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=GOOGLE_API_KEY,
        )
    # Fallback to Claude when Google key is unavailable
    return ChatAnthropic(
        model="claude-haiku-4-5-20251001",
        api_key=ANTHROPIC_API_KEY,
    )


_LLM_MAP = {
    LLMTask.TREND_RESEARCHER: _build_trend_researcher,
    LLMTask.PROMPT_GENERATOR: lambda: ChatAnthropic(
        model="claude-sonnet-4-6",
        api_key=ANTHROPIC_API_KEY,
    ),
    LLMTask.PROMPT_GUARD: lambda: ChatAnthropic(
        model="claude-haiku-4-5-20251001",
        api_key=ANTHROPIC_API_KEY,
    ),
    LLMTask.PROMPT_REVISER: lambda: ChatAnthropic(
        model="claude-sonnet-4-6",
        api_key=ANTHROPIC_API_KEY,
    ),
    LLMTask.COMPLIANCE_CHECKER: lambda: ChatAnthropic(
        model="claude-haiku-4-5-20251001",
        api_key=ANTHROPIC_API_KEY,
    ),
    LLMTask.METADATA_GENERATOR: lambda: ChatAnthropic(
        model="claude-haiku-4-5-20251001",
        api_key=ANTHROPIC_API_KEY,
    ),
}


def get_llm(task: LLMTask):
    return _LLM_MAP[task]()
