import json
import os
import uuid
from typing import Optional


class ImageReviewQueue:
    def __init__(self, queue_file: str = "review_queue/queue.json"):
        self.queue_file = queue_file
        os.makedirs(os.path.dirname(queue_file), exist_ok=True)
        if not os.path.exists(queue_file):
            self._write([])

    def _read(self) -> list:
        with open(self.queue_file) as f:
            return json.load(f)

    def _write(self, data: list):
        with open(self.queue_file, "w") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add(self, image_path: str, guarded_prompt: str, title: str,
            keywords: list, category: str, asset_type: str, track: str,
            revision_history: list = None, thread_id: str = None) -> str:
        draft_id = str(uuid.uuid4())[:8]
        items = self._read()
        items.append({
            "draft_id": draft_id,
            "track": track,
            "thread_id": thread_id or "",
            "image_path": image_path,
            "guarded_prompt": guarded_prompt,
            "title": title,
            "keywords": keywords,
            "category": category,
            "asset_type": asset_type,
            "is_ai_generated": True,
            "review_status": "pending",
            "revision_history": revision_history or [],
        })
        self._write(items)
        return draft_id

    def get(self, draft_id: str) -> Optional[dict]:
        return next((i for i in self._read() if i["draft_id"] == draft_id), None)

    def list_pending(self) -> list:
        return [i for i in self._read() if i["review_status"] == "pending"]

    def approve(self, draft_id: str):
        items = self._read()
        for item in items:
            if item["draft_id"] == draft_id:
                item["review_status"] = "approved"
        self._write(items)

    def reject(self, draft_id: str):
        items = self._read()
        for item in items:
            if item["draft_id"] == draft_id:
                item["review_status"] = "rejected"
        self._write(items)
