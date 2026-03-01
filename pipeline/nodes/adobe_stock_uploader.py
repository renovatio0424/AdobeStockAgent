"""
Adobe Stock 업로드 노드.

흐름:
  1. 이미지에 XMP 메타데이터 임베드 (title, keywords, category, AI 플래그)
  2. SFTP로 Adobe Stock 서버에 업로드
  3. upload_log.json에 결과 기록

SFTP 자격증명 미설정 시 → POC 시뮬레이션 모드로 자동 폴백
"""
import json
import os
from datetime import datetime

from pipeline.state import ImagePipelineState
from tools.metadata_embedder import embed_metadata
from tools.adobe_stock_sftp import upload_image, AdobeStockSFTPError
from config import ADOBE_STOCK_SFTP_HOST


async def adobe_stock_uploader_node(state: ImagePipelineState) -> ImagePipelineState:
    image_path = state["image_path"]
    title = state["title"]
    keywords = state["keywords"]
    category = state["category"]
    asset_type = state["asset_type"]
    draft_id = state["draft_id"]

    # ── 1. XMP 메타데이터 임베드 ────────────────────────────────────
    try:
        embed_metadata(
            image_path=image_path,
            title=title,
            keywords=keywords,
            category=category,
            description=title,
            is_ai_generated=True,
        )
        print(f"[메타데이터] XMP 임베드 완료: {image_path}")
    except Exception as e:
        print(f"[메타데이터] XMP 임베드 실패 (업로드 계속): {e}")

    # ── 2. SFTP 업로드 ───────────────────────────────────────────────
    upload_status = "simulated"
    upload_message = ""
    remote_path = ""

    if ADOBE_STOCK_SFTP_HOST:
        try:
            result = upload_image(image_path)
            upload_status = result["status"]
            remote_path = result["remote_path"]
            upload_message = result["message"]
            print(f"[업로드] {upload_message}")
            print(f"[업로드] ⚠️  Adobe Stock 웹에서 AI 생성 체크박스를 수동으로 확인하세요.")
        except AdobeStockSFTPError as e:
            upload_status = "error"
            upload_message = str(e)
            print(f"[업로드] SFTP 실패: {e}")
        except Exception as e:
            upload_status = "error"
            upload_message = f"예상치 못한 오류: {e}"
            print(f"[업로드] 오류: {e}")
    else:
        upload_message = "SFTP 미설정 — POC 시뮬레이션 모드"
        print(f"[POC] Adobe Stock 업로드 시뮬레이션 완료: {draft_id}")

    # ── 3. 업로드 로그 기록 ──────────────────────────────────────────
    log_entry = {
        "uploaded_at": datetime.now().isoformat(),
        "draft_id": draft_id,
        "image_path": image_path,
        "remote_path": remote_path,
        "upload_status": upload_status,
        "upload_message": upload_message,
        "title": title,
        "keywords": keywords,
        "category": category,
        "asset_type": asset_type,
        "is_ai_generated": True,
        "track": state["track"],
        "ai_flag_confirmed": False,  # 웹 UI에서 수동 확인 필요
    }

    log_file = "upload_log.json"
    logs = []
    if os.path.exists(log_file):
        with open(log_file) as f:
            logs = json.load(f)
    logs.append(log_entry)
    with open(log_file, "w") as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)

    return {**state, "review_status": "uploaded"}
