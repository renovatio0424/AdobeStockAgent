import json
from langchain_core.messages import HumanMessage
from pipeline.state import ImagePipelineState
from pipeline.llm_router import get_llm, LLMTask
from rules.adobe_stock_rules import classify_asset_type

METADATA_PROMPT = """Adobe Stock 판매용 이미지 메타데이터를 JSON으로 생성하세요.
키: title(50자 이내), keywords(10-50개 영어 키워드 배열), category(Adobe Stock 카테고리명)
금지: 실존 인물명, 작가명, 브랜드명, 가상 캐릭터명
프롬프트: {prompt}
JSON만 반환하세요."""


async def metadata_generator_node(state: ImagePipelineState) -> ImagePipelineState:
    prompt = state["guarded_prompt"]
    asset_type = classify_asset_type(prompt)
    llm = get_llm(LLMTask.METADATA_GENERATOR)

    response = await llm.ainvoke([HumanMessage(
        content=METADATA_PROMPT.format(prompt=prompt)
    )])

    try:
        raw = response.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1].lstrip("json").strip()
        metadata = json.loads(raw)
    except json.JSONDecodeError:
        metadata = {"title": prompt[:50], "keywords": [], "category": "Backgrounds"}

    return {
        **state,
        "title": metadata.get("title", "")[:50],
        "keywords": metadata.get("keywords", [])[:50],
        "category": metadata.get("category", ""),
        "asset_type": asset_type,
        "is_ai_generated": True,
    }
