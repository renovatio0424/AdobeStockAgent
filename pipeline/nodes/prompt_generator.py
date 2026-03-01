from langchain_core.messages import HumanMessage
from pipeline.state import ImagePipelineState
from pipeline.llm_router import get_llm, LLMTask

VOLUME_SYSTEM = """당신은 Adobe Stock용 이미지 프롬프트 전문가입니다.
패턴·텍스처·배경 이미지에 특화된 프롬프트를 영어로 작성하세요.
Extended License 구매를 유발할 만큼 상업적으로 활용도 높은 이미지를 목표로 합니다.
실존 인물, 작가명, 브랜드, 가상 캐릭터는 절대 포함하지 마세요.

반드시 지킬 규칙:
- 마크다운, 제목, 불릿 등 서식 없이 순수 영어 프롬프트 텍스트만 출력하세요.
- 설명이나 주석 없이 프롬프트 문장만 반환하세요."""

PREMIUM_SYSTEM = """당신은 Adobe Stock용 이미지 프롬프트 전문가입니다.
테크·AI·미래도시·과학 개념의 고품질 이미지에 특화된 프롬프트를 영어로 작성하세요.
Premium Collection 진입을 목표로 독창적이고 구체적인 시각 설명을 제공합니다.
실존 인물, 작가명, 브랜드, 가상 캐릭터는 절대 포함하지 마세요.

반드시 지킬 규칙:
- 마크다운, 제목, 불릿 등 서식 없이 순수 영어 프롬프트 텍스트만 출력하세요.
- 설명이나 주석 없이 프롬프트 문장만 반환하세요."""


async def prompt_generator_node(state: ImagePipelineState) -> ImagePipelineState:
    llm = get_llm(LLMTask.PROMPT_GENERATOR)
    track = state["track"]
    category_hint = state.get("category_hint", "")
    trend_keywords = state.get("trend_keywords", [])

    if track == "premium" and trend_keywords:
        user_msg = (
            f"카테고리: {category_hint}\n"
            f"트렌드 키워드: {', '.join(trend_keywords)}\n"
            "위 키워드를 반영한 Adobe Stock Premium 이미지 프롬프트를 1개 작성하세요."
        )
        system = PREMIUM_SYSTEM
    else:
        user_msg = (
            f"카테고리: {category_hint or 'abstract patterns'}\n"
            "Adobe Stock Volume 트랙용 패턴·배경·텍스처 프롬프트를 1개 작성하세요."
        )
        system = VOLUME_SYSTEM

    response = await llm.ainvoke([HumanMessage(content=f"{system}\n\n{user_msg}")])
    raw = response.content.strip()
    # 마크다운 헤더/불릿이 포함된 경우 첫 번째 실제 문장만 추출
    lines = [l.strip() for l in raw.splitlines() if l.strip() and not l.strip().startswith("#")]
    clean_prompt = " ".join(lines) if lines else raw
    return {**state, "raw_prompt": clean_prompt}
