from langchain_core.messages import HumanMessage
from pipeline.state import ImagePipelineState
from pipeline.llm_router import get_llm, LLMTask

TREND_PROMPT = """Adobe Stock에서 잘 팔리는 '{category}' 카테고리의 현재 트렌드 키워드 5개를 추출하세요.
영어 키워드만, 쉼표로 구분해서 반환하세요."""


async def trend_researcher_node(state: ImagePipelineState) -> ImagePipelineState:
    category = state.get("category_hint", "technology concepts")
    llm = get_llm(LLMTask.TREND_RESEARCHER)
    response = await llm.ainvoke([HumanMessage(
        content=TREND_PROMPT.format(category=category)
    )])
    keywords = [k.strip() for k in response.content.split(",") if k.strip()]
    return {**state, "trend_keywords": keywords[:5]}
