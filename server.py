import asyncio
import uuid
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types
from langgraph.types import Command

from pipeline.graph import build_graph
from pipeline.state import get_initial_state
from review_queue.manager import ImageReviewQueue
from config import REVIEW_QUEUE_FILE

app = Server("adobe-stock-agent")
_graph = build_graph()
_queue = ImageReviewQueue(queue_file=REVIEW_QUEUE_FILE)


@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="run_image_pipeline",
            description="이미지 생성 파이프라인 실행. 트랙(volume/premium/both)과 카테고리 힌트를 받아 이미지를 생성합니다.",
            inputSchema={
                "type": "object",
                "properties": {
                    "track": {
                        "type": "string",
                        "enum": ["volume", "premium", "both"],
                        "description": "volume: 패턴·배경 / premium: 테크·3D 개념 / both: 두 트랙 동시",
                    },
                    "category_hint": {
                        "type": "string",
                        "description": "카테고리 힌트 (예: abstract patterns, futuristic city)",
                    },
                },
            },
        ),
        types.Tool(
            name="get_review_queue",
            description="검토 대기 중인 이미지 목록을 조회합니다.",
            inputSchema={"type": "object", "properties": {}},
        ),
        types.Tool(
            name="approve_and_upload",
            description="이미지를 승인하고 Adobe Stock에 업로드합니다.",
            inputSchema={
                "type": "object",
                "properties": {"draft_id": {"type": "string", "description": "승인할 draft ID"}},
                "required": ["draft_id"],
            },
        ),
        types.Tool(
            name="reject_draft",
            description="이미지를 거절하고 폐기합니다.",
            inputSchema={
                "type": "object",
                "properties": {
                    "draft_id": {"type": "string"},
                    "reason": {"type": "string", "description": "거절 이유 (선택)"},
                },
                "required": ["draft_id"],
            },
        ),
        types.Tool(
            name="regenerate_with_feedback",
            description="사람의 피드백을 반영해 이미지를 재생성합니다. 횟수 제한 없음.",
            inputSchema={
                "type": "object",
                "properties": {
                    "draft_id": {"type": "string"},
                    "feedback": {"type": "string", "description": "개선 지시 (예: 색상을 더 따뜻하게)"},
                },
                "required": ["draft_id", "feedback"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name == "run_image_pipeline":
        track = arguments.get("track", "volume")
        category_hint = arguments.get("category_hint", "")

        if track == "both":
            results = []
            for t in ["volume", "premium"]:
                state = get_initial_state(track=t, category_hint=category_hint)
                config = {"configurable": {"thread_id": str(uuid.uuid4())}}
                try:
                    result = await _graph.ainvoke(state, config)
                    results.append(f"{t} 트랙 완료: draft_id={result.get('draft_id', '')}")
                except Exception as e:
                    results.append(f"{t} 트랙 실패: {e}")
            return [types.TextContent(type="text", text="\n".join(results))]

        state = get_initial_state(track=track, category_hint=category_hint)
        config = {"configurable": {"thread_id": str(uuid.uuid4())}}
        try:
            result = await _graph.ainvoke(state, config)
            draft_id = result.get("draft_id", "")
            return [types.TextContent(
                type="text",
                text=f"파이프라인 완료. draft_id: {draft_id}\nget_review_queue로 이미지를 확인하세요.",
            )]
        except Exception as e:
            return [types.TextContent(type="text", text=f"파이프라인 실패: {e}")]

    elif name == "get_review_queue":
        pending = _queue.list_pending()
        if not pending:
            return [types.TextContent(type="text", text="검토 대기 이미지 없음.")]
        lines = []
        for item in pending:
            lines.append(
                f"ID: {item['draft_id']} | 트랙: {item['track']}\n"
                f"제목: {item['title']}\n"
                f"이미지: {item['image_path']}\n"
                f"재생성 횟수: {len(item.get('revision_history', []))}"
            )
        return [types.TextContent(type="text", text="\n---\n".join(lines))]

    elif name == "approve_and_upload":
        draft_id = arguments["draft_id"]
        draft = _queue.get(draft_id)
        if not draft:
            return [types.TextContent(type="text", text=f"draft_id {draft_id} 없음.")]

        thread_id = draft.get("thread_id", "")
        if not thread_id:
            return [types.TextContent(type="text", text=f"thread_id 없음. 파이프라인을 다시 실행해주세요.")]

        _queue.approve(draft_id)

        config = {"configurable": {"thread_id": thread_id}}
        try:
            await _graph.ainvoke(
                Command(resume={"review_status": "approved"}),
                config,
            )
            return [types.TextContent(type="text", text=f"{draft_id} 승인 완료. Adobe Stock 업로드 완료.")]
        except Exception as e:
            return [types.TextContent(type="text", text=f"업로드 실패: {e}")]

    elif name == "reject_draft":
        draft_id = arguments["draft_id"]
        reason = arguments.get("reason", "이유 없음")
        if not _queue.get(draft_id):
            return [types.TextContent(type="text", text=f"draft_id {draft_id} 없음.")]
        _queue.reject(draft_id)
        return [types.TextContent(type="text", text=f"{draft_id} 거절됨. 이유: {reason}")]

    elif name == "regenerate_with_feedback":
        draft_id = arguments["draft_id"]
        feedback = arguments["feedback"]
        draft = _queue.get(draft_id)
        if not draft:
            return [types.TextContent(type="text", text=f"draft_id {draft_id} 없음.")]

        thread_id = draft.get("thread_id", "")
        if not thread_id:
            return [types.TextContent(type="text", text=f"thread_id 없음. 파이프라인을 다시 실행해주세요.")]

        config = {"configurable": {"thread_id": thread_id}}
        try:
            await _graph.ainvoke(
                Command(resume={"review_status": "regenerate", "feedback": feedback}),
                config,
            )
            return [types.TextContent(type="text", text=f"{draft_id} 피드백 반영 재생성 시작됨.")]
        except Exception as e:
            return [types.TextContent(type="text", text=f"재생성 실패: {e}")]

    return [types.TextContent(type="text", text=f"알 수 없는 툴: {name}")]


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
