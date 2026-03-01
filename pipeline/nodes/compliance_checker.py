from PIL import Image
from langchain_core.messages import HumanMessage
from pipeline.state import ImagePipelineState
from pipeline.llm_router import get_llm, LLMTask
from tools.image_utils import check_resolution
from config import MIN_RESOLUTION_MP

ANATOMY_CHECK_PROMPT = """이 이미지 프롬프트가 사람이나 동물을 포함하나요?
포함한다면 해부학적 오류(손가락 개수 이상, 얼굴 변형 등)가 의심되나요?
'PASS' 또는 'FAIL: <이유>' 형식으로만 답하세요.

프롬프트: {prompt}"""


async def compliance_checker_node(state: ImagePipelineState) -> ImagePipelineState:
    image_path = state["image_path"]
    issues = []

    resolution_result = check_resolution(image_path, min_mp=MIN_RESOLUTION_MP)
    with Image.open(image_path) as img:
        resolution = img.size

    if not resolution_result["passed"]:
        issues.append(resolution_result["issue"])
        return {
            **state,
            "image_resolution": resolution,
            "compliance_passed": False,
            "compliance_issues": issues,
        }

    prompt = state.get("guarded_prompt", "")
    if any(kw in prompt.lower() for kw in ["person", "people", "human", "woman", "man", "animal"]):
        llm = get_llm(LLMTask.COMPLIANCE_CHECKER)
        response = await llm.ainvoke([HumanMessage(
            content=ANATOMY_CHECK_PROMPT.format(prompt=prompt)
        )])
        if response.content.strip().startswith("FAIL"):
            issues.append(f"해부학 오류 의심: {response.content}")

    return {
        **state,
        "image_resolution": resolution,
        "compliance_passed": len(issues) == 0,
        "compliance_issues": issues,
    }
