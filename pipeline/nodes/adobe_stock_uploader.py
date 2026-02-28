# POC 단계: 실제 업로드 대신 upload_log.json에 기록
import json
import os
from datetime import datetime
from pipeline.state import ImagePipelineState


async def adobe_stock_uploader_node(state: ImagePipelineState) -> ImagePipelineState:
    log_entry = {
        "uploaded_at": datetime.now().isoformat(),
        "draft_id": state["draft_id"],
        "image_path": state["image_path"],
        "title": state["title"],
        "keywords": state["keywords"],
        "category": state["category"],
        "asset_type": state["asset_type"],
        "is_ai_generated": True,
        "track": state["track"],
    }

    log_file = "upload_log.json"
    logs = []
    if os.path.exists(log_file):
        with open(log_file) as f:
            logs = json.load(f)
    logs.append(log_entry)
    with open(log_file, "w") as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)

    print(f"[POC] Adobe Stock 업로드 시뮬레이션 완료: {state['draft_id']}")
    return {**state, "review_status": "uploaded"}
