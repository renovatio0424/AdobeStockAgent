# pipeline/state.py
from typing import TypedDict, Optional


class RevisionRecord(TypedDict):
    round: int
    prompt: str
    feedback: Optional[str]
    image_path: str


class ImagePipelineState(TypedDict):
    track: str
    category_hint: str
    trend_keywords: list[str]
    raw_prompt: str
    guarded_prompt: str
    prompt_violations: list[str]
    image_path: str
    image_resolution: tuple[int, int]
    compliance_passed: bool
    compliance_issues: list[str]
    title: str
    keywords: list[str]
    category: str
    asset_type: str
    is_ai_generated: bool
    draft_id: str
    review_status: str
    reject_reason: str
    feedback: str
    revised_prompt: str
    regeneration_count: int
    revision_history: list[RevisionRecord]
    error: Optional[str]


def get_initial_state(
    track: str = "volume",
    category_hint: str = "",
) -> ImagePipelineState:
    return ImagePipelineState(
        track=track,
        category_hint=category_hint,
        trend_keywords=[],
        raw_prompt="",
        guarded_prompt="",
        prompt_violations=[],
        image_path="",
        image_resolution=(0, 0),
        compliance_passed=False,
        compliance_issues=[],
        title="",
        keywords=[],
        category="",
        asset_type="illustration",
        is_ai_generated=True,
        draft_id="",
        review_status="pending",
        reject_reason="",
        feedback="",
        revised_prompt="",
        regeneration_count=0,
        revision_history=[],
        error=None,
    )
