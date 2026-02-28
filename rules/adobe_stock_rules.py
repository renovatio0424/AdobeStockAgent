# rules/adobe_stock_rules.py
import re
from typing import TypedDict

FORBIDDEN_PATTERNS = [
    # 실존 작가명
    r"\bvan gogh\b", r"\bpicasso\b", r"\bbanksy\b", r"\bmonet\b",
    r"\bwarhol\b", r"\bdali\b", r"\brembrandt\b", r"\bklimt\b",
    # 실존 인물
    r"\belon musk\b", r"\btaylor swift\b", r"\bobama\b", r"\btrump\b",
    # 가상 캐릭터 / IP
    r"\bspider.?man\b", r"\bbatman\b", r"\bsuperman\b", r"\bmickey mouse\b",
    r"\bghibli\b", r"\bmarvel\b", r"\bdc comics\b", r"\bpikachu\b",
    r"\bminecraft\b", r"\bfortnite\b",
    # 브랜드
    r"\bapple logo\b", r"\bnike\b", r"\bcoca.?cola\b",
    r"\bstarbucks\b", r"\bgoogle logo\b", r"\bfacebook\b",
    # 정부기관
    r"\bcia\b", r"\bfbi\b", r"\bnsa\b", r"\bmi6\b",
]

PHOTOREALISTIC_KEYWORDS = [
    "photorealistic", "photograph", "photo", "realistic",
    "real", "lifelike", "natural lighting", "dslr",
]

ILLUSTRATION_KEYWORDS = [
    "abstract", "digital art", "illustration", "cartoon",
    "pattern", "texture", "vector", "geometric", "fantasy",
    "surreal", "concept art", "3d render",
]


class ValidationResult(TypedDict):
    passed: bool
    violations: list[str]


def validate_prompt(prompt: str) -> ValidationResult:
    """Adobe Stock Rule 1: 금지어 검증"""
    lower = prompt.lower()
    violations = []
    for pattern in FORBIDDEN_PATTERNS:
        if re.search(pattern, lower):
            violations.append(f"금지 패턴 감지: '{pattern}'")
    return ValidationResult(passed=len(violations) == 0, violations=violations)


def classify_asset_type(prompt: str) -> str:
    """Adobe Stock Rule 3: photo vs illustration 분류"""
    lower = prompt.lower()
    photo_score = sum(1 for kw in PHOTOREALISTIC_KEYWORDS if kw in lower)
    illust_score = sum(1 for kw in ILLUSTRATION_KEYWORDS if kw in lower)
    return "photo" if photo_score > illust_score else "illustration"


MIN_RESOLUTION_MP = 4.0
MIN_WIDTH = 2048
MIN_HEIGHT = 2048
MAX_REGENERATION_COUNT = 3
