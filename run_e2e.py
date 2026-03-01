"""
AdobeStockAgent E2E 실행 스크립트
- Volume 트랙으로 실제 이미지 생성 → 검토 큐 → 승인/거절 처리
"""
import asyncio
import json
import sys
import uuid

from pipeline.graph import build_graph
from pipeline.state import get_initial_state
from review_queue.manager import ImageReviewQueue
from config import REVIEW_QUEUE_FILE


def print_divider(title=""):
    print(f"\n{'='*60}")
    if title:
        print(f"  {title}")
        print(f"{'='*60}")


async def run_pipeline(track="volume", category_hint="abstract geometric patterns"):
    print_divider(f"파이프라인 시작 — Track: {track.upper()}")
    print(f"  카테고리 힌트: {category_hint}")

    graph = build_graph()
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    initial_state = get_initial_state(track=track, category_hint=category_hint)

    print(f"\n  thread_id: {thread_id}")
    print("  파이프라인 실행 중...\n")

    async for event in graph.astream(initial_state, config=config, stream_mode="updates"):
        for node_name, node_output in event.items():
            if node_name == "__interrupt__":
                continue  # interrupt_before 이벤트 — 아래 get_state로 처리
            if isinstance(node_output, dict):
                err = node_output.get("error")
                if err:
                    print(f"  [{node_name}] ❌ 오류: {err}")
                else:
                    status_fields = {}
                    if node_output.get("guarded_prompt"):
                        status_fields["prompt"] = node_output["guarded_prompt"][:60] + "..."
                    if node_output.get("image_path"):
                        status_fields["image"] = node_output["image_path"]
                    if "compliance_passed" in node_output:
                        status_fields["compliance"] = "✅" if node_output["compliance_passed"] else "❌"
                    if node_output.get("title"):
                        status_fields["title"] = node_output["title"]
                    if node_output.get("draft_id"):
                        status_fields["draft_id"] = node_output["draft_id"]

                    detail = ", ".join(f"{k}={v}" for k, v in status_fields.items())
                    print(f"  [{node_name}] ✅ 완료" + (f" — {detail}" if detail else ""))

    # interrupt_before=["human_review_gate"] 로 중단됐는지 확인
    state_snapshot = graph.get_state(config)
    if state_snapshot.next and "human_review_gate" in state_snapshot.next:
        current = state_snapshot.values
        draft_id = current.get("draft_id")
        image_path = current.get("image_path")
        title = current.get("title")
        prompt = current.get("guarded_prompt", "")

        print_divider("Human Review Gate 도달")
        print(f"  draft_id  : {draft_id}")
        print(f"  이미지 경로: {image_path}")
        print(f"  제목      : {title}")
        print(f"  프롬프트  : {prompt[:80]}...")
        print(f"  재생성 횟수: {current.get('regeneration_count', 0)}")
        return graph, config, draft_id, image_path

    return graph, config, None, None


async def handle_review(graph, config, draft_id, action="approve", feedback=""):
    print_divider(f"검토 결정: {action.upper()}")

    queue = ImageReviewQueue(queue_file=REVIEW_QUEUE_FILE)

    if action == "approve":
        queue.approve(draft_id)
        graph.update_state(config, {"review_status": "approved"})
        print("  ✅ 승인 처리 — Adobe Stock 업로드 진행 중...")
    elif action == "reject":
        queue.reject(draft_id)
        graph.update_state(config, {"review_status": "rejected", "reject_reason": "사용자 거절"})
        print("  ❌ 거절 처리")
    elif action == "regenerate":
        msg = feedback or "더 선명하고 밝은 색상으로 개선해주세요."
        graph.update_state(config, {"review_status": "regenerate", "feedback": msg})
        print(f"  🔄 재생성 요청 — 피드백: {msg}")

    print("  그래프 재개 중...")
    async for event in graph.astream(None, config=config, stream_mode="updates"):
        for node_name, node_output in event.items():
            if node_name == "__interrupt__":
                continue
            if isinstance(node_output, dict):
                err = node_output.get("error")
                if err:
                    print(f"  [{node_name}] ❌ 오류: {err}")
                else:
                    detail = ""
                    if node_output.get("title"):
                        detail = f" — title={node_output['title']}"
                    elif node_output.get("draft_id"):
                        detail = f" — draft_id={node_output['draft_id']}"
                    print(f"  [{node_name}] ✅ 완료{detail}")

    if action == "approve":
        print_divider("업로드 완료")
        upload_log = "upload_log.json"
        try:
            import os
            if os.path.exists(upload_log):
                with open(upload_log) as f:
                    logs = json.load(f)
                last = logs[-1] if logs else {}
                print(f"  draft_id    : {last.get('draft_id')}")
                print(f"  status      : {last.get('upload_status')}")
                print(f"  업로드 시각 : {last.get('uploaded_at')}")
                print(f"  이미지 경로 : {last.get('image_path')}")
        except Exception as e:
            print(f"  (로그 읽기 실패: {e})")


def show_queue():
    queue = ImageReviewQueue(queue_file=REVIEW_QUEUE_FILE)
    items = queue.list_pending()
    print_divider(f"검토 대기 큐 ({len(items)}개)")
    for item in items:
        print(f"  draft_id : {item['draft_id']}")
        print(f"  이미지   : {item.get('image_path', 'N/A')}")
        print(f"  제목     : {item.get('title', 'N/A')}")
        print(f"  status   : {item.get('review_status', 'N/A')}")
        print()


async def main():
    args = sys.argv[1:]
    action = args[0] if args else "full"

    if action == "queue":
        show_queue()
        return

    # 1단계: 파이프라인 실행 (Human Review Gate까지)
    graph, config, draft_id, image_path = await run_pipeline(
        track="volume",
        category_hint="abstract geometric patterns, vibrant colors",
    )

    if not draft_id:
        print("\n파이프라인이 Review Gate 전에 종료되었습니다.")
        return

    print_divider("검토 대기 중")
    print(f"  생성된 이미지: {image_path}")
    show_queue()

    # 2단계: 결정
    if action == "approve":
        await handle_review(graph, config, draft_id, action="approve")
    elif action == "reject":
        await handle_review(graph, config, draft_id, action="reject")
    elif action == "regenerate":
        feedback = " ".join(args[1:]) if len(args) > 1 else "더 선명하고 생동감 있는 색상으로 수정해주세요."
        await handle_review(graph, config, draft_id, action="regenerate", feedback=feedback)
    else:
        # interactive
        print("\n어떤 결정을 내리겠습니까?")
        print("  1) approve    — 승인 후 Adobe Stock 업로드 시뮬레이션")
        print("  2) reject     — 이미지 폐기")
        print("  3) regenerate — 피드백 기반 재생성")
        choice = input("\n선택 (1/2/3): ").strip()

        if choice == "1":
            await handle_review(graph, config, draft_id, action="approve")
        elif choice == "2":
            await handle_review(graph, config, draft_id, action="reject")
        elif choice == "3":
            feedback = input("피드백 입력: ").strip()
            await handle_review(graph, config, draft_id, action="regenerate", feedback=feedback)
        else:
            print("유효하지 않은 선택입니다.")


if __name__ == "__main__":
    asyncio.run(main())
