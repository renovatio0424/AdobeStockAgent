import uuid
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt

from pipeline.state import ImagePipelineState, get_initial_state
from pipeline.nodes.trend_researcher import trend_researcher_node
from pipeline.nodes.prompt_generator import prompt_generator_node
from pipeline.nodes.prompt_guard import prompt_guard_node
from pipeline.nodes.image_generator import image_generator_node
from pipeline.nodes.compliance_checker import compliance_checker_node
from pipeline.nodes.metadata_generator import metadata_generator_node
from pipeline.nodes.prompt_reviser import prompt_reviser_node
from pipeline.nodes.adobe_stock_uploader import adobe_stock_uploader_node
from review_queue.manager import ImageReviewQueue
from config import REVIEW_QUEUE_FILE


async def save_to_queue_node(state: ImagePipelineState) -> ImagePipelineState:
    from langgraph.config import get_config
    queue = ImageReviewQueue(queue_file=REVIEW_QUEUE_FILE)

    try:
        config = get_config()
        thread_id = config.get("configurable", {}).get("thread_id", "")
    except Exception:
        thread_id = ""

    draft_id = queue.add(
        image_path=state["image_path"],
        guarded_prompt=state["guarded_prompt"],
        title=state["title"],
        keywords=state["keywords"],
        category=state["category"],
        asset_type=state["asset_type"],
        track=state["track"],
        revision_history=state.get("revision_history", []),
        thread_id=thread_id,
    )
    return {**state, "draft_id": draft_id}


async def human_review_gate(state: ImagePipelineState) -> ImagePipelineState:
    interrupt({
        "message": "이미지를 검토하고 결정해주세요.",
        "draft_id": state["draft_id"],
        "image_path": state["image_path"],
        "title": state["title"],
        "prompt": state["guarded_prompt"],
        "regeneration_count": state["regeneration_count"],
        "actions": ["approve", "reject", "regenerate (피드백 입력)"],
    })
    return state  # pragma: no cover


def route_entry(state: ImagePipelineState) -> str:
    return "trend_researcher" if state["track"] == "premium" else "prompt_generator"


def route_after_compliance(state: ImagePipelineState) -> str:
    if state.get("error"):
        return "error_end"
    if state["compliance_passed"]:
        return "metadata_generator"
    # 자동 재시도 최대 2회 (compliance 자동 루프)
    auto_retry_count = state.get("_auto_retry_count", 0)
    if auto_retry_count < 2:
        return "image_generator"
    return "error_end"


def route_after_review(state: ImagePipelineState) -> str:
    status = state.get("review_status", "pending")
    if status == "approved":
        return "adobe_stock_uploader"
    if status == "rejected":
        return END
    if status == "regenerate":
        return "prompt_reviser"  # 횟수 제한 없음
    return END


def build_graph():
    builder = StateGraph(ImagePipelineState)

    builder.add_node("trend_researcher", trend_researcher_node)
    builder.add_node("prompt_generator", prompt_generator_node)
    builder.add_node("prompt_guard", prompt_guard_node)
    builder.add_node("image_generator", image_generator_node)
    builder.add_node("compliance_checker", compliance_checker_node)
    builder.add_node("metadata_generator", metadata_generator_node)
    builder.add_node("save_to_queue", save_to_queue_node)
    builder.add_node("human_review_gate", human_review_gate)
    builder.add_node("prompt_reviser", prompt_reviser_node)
    builder.add_node("adobe_stock_uploader", adobe_stock_uploader_node)

    builder.set_conditional_entry_point(route_entry, {
        "trend_researcher": "trend_researcher",
        "prompt_generator": "prompt_generator",
    })

    builder.add_edge("trend_researcher", "prompt_generator")
    builder.add_edge("prompt_generator", "prompt_guard")
    builder.add_edge("prompt_guard", "image_generator")
    builder.add_edge("image_generator", "compliance_checker")

    builder.add_conditional_edges("compliance_checker", route_after_compliance, {
        "metadata_generator": "metadata_generator",
        "image_generator": "image_generator",
        "error_end": END,
    })

    builder.add_edge("metadata_generator", "save_to_queue")
    builder.add_edge("save_to_queue", "human_review_gate")

    builder.add_conditional_edges("human_review_gate", route_after_review, {
        "adobe_stock_uploader": "adobe_stock_uploader",
        "prompt_reviser": "prompt_reviser",
        END: END,
    })

    builder.add_edge("prompt_reviser", "prompt_guard")
    builder.add_edge("adobe_stock_uploader", END)

    checkpointer = MemorySaver()
    return builder.compile(checkpointer=checkpointer)
