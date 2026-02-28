import pytest
from review_queue.manager import ImageReviewQueue

@pytest.fixture
def queue(tmp_path):
    return ImageReviewQueue(queue_file=str(tmp_path / "queue.json"))

def test_add_returns_draft_id(queue):
    draft_id = queue.add(
        image_path="/tmp/test.png", guarded_prompt="Abstract pattern",
        title="Blue Pattern", keywords=["abstract", "blue"],
        category="Backgrounds", asset_type="illustration", track="volume",
    )
    assert draft_id != ""

def test_list_pending_returns_added_item(queue):
    queue.add(image_path="/tmp/a.png", guarded_prompt="p", title="t",
              keywords=[], category="c", asset_type="illustration", track="volume")
    pending = queue.list_pending()
    assert len(pending) == 1

def test_approve_changes_status(queue):
    draft_id = queue.add(image_path="/tmp/a.png", guarded_prompt="p", title="t",
                         keywords=[], category="c", asset_type="illustration", track="volume")
    queue.approve(draft_id)
    item = queue.get(draft_id)
    assert item["review_status"] == "approved"

def test_reject_changes_status(queue):
    draft_id = queue.add(image_path="/tmp/a.png", guarded_prompt="p", title="t",
                         keywords=[], category="c", asset_type="illustration", track="volume")
    queue.reject(draft_id)
    item = queue.get(draft_id)
    assert item["review_status"] == "rejected"
