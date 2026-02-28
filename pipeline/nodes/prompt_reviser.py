from langchain_core.messages import HumanMessage
from pipeline.state import ImagePipelineState, RevisionRecord
from pipeline.llm_router import get_llm, LLMTask

REVISE_SYSTEM = """Adobe Stock 이미지 프롬프트를 사용자 피드백에 맞게 수정하세요.
원본 프롬프트의 핵심 주제를 유지하면서 피드백을 반영하세요.
실존 인물, 작가명, 브랜드는 절대 포함하지 마세요.
수정된 영어 프롬프트만 반환하세요."""


async def prompt_reviser_node(state: ImagePipelineState) -> ImagePipelineState:
    current_prompt = state.get("guarded_prompt", "")
    feedback = state.get("feedback", "")
    count = state.get("regeneration_count", 0)
    history = list(state.get("revision_history", []))

    history.append(RevisionRecord(
        round=count + 1,
        prompt=current_prompt,
        feedback=feedback,
        image_path=state.get("image_path", ""),
    ))

    llm = get_llm(LLMTask.PROMPT_REVISER)
    response = await llm.ainvoke([HumanMessage(
        content=f"{REVISE_SYSTEM}\n\n원본 프롬프트: {current_prompt}\n피드백: {feedback}\n\n수정된 프롬프트:"
    )])
    revised = response.content.strip()

    return {
        **state,
        "revised_prompt": revised,
        "regeneration_count": count + 1,
        "revision_history": history,
    }
