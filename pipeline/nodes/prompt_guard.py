from langchain_core.messages import HumanMessage
from pipeline.state import ImagePipelineState
from pipeline.llm_router import get_llm, LLMTask
from rules.adobe_stock_rules import validate_prompt

REWRITE_SYSTEM = """Adobe Stock 정책 위반 프롬프트를 안전하게 재작성하세요.
규칙: 실존 인물·작가명·브랜드·가상 캐릭터·정부기관을 일반적 표현으로 대체.
원래 의도와 시각적 느낌은 최대한 유지하면서 프롬프트만 반환하세요."""


async def prompt_guard_node(state: ImagePipelineState) -> ImagePipelineState:
    prompt = state.get("revised_prompt") or state["raw_prompt"]
    validation = validate_prompt(prompt)

    if validation["passed"]:
        return {**state, "guarded_prompt": prompt, "prompt_violations": []}

    llm = get_llm(LLMTask.PROMPT_GUARD)
    violations_str = "\n".join(validation["violations"])
    response = await llm.ainvoke([HumanMessage(
        content=f"{REWRITE_SYSTEM}\n\n원본: {prompt}\n위반사항:\n{violations_str}\n\n재작성:"
    )])
    rewritten = response.content.strip()
    return {
        **state,
        "guarded_prompt": rewritten,
        "prompt_violations": validation["violations"],
    }
