# tools/image_utils.py
from PIL import Image
from typing import TypedDict


class ResolutionResult(TypedDict):
    passed: bool
    width: int
    height: int
    megapixels: float
    issue: str


def get_megapixels(width: int, height: int) -> float:
    return round((width * height) / 1_000_000, 2)


def check_resolution(image_path: str, min_mp: float = 4.0) -> ResolutionResult:
    """최소 4MP 해상도 검증"""
    with Image.open(image_path) as img:
        width, height = img.size
    mp = get_megapixels(width, height)
    passed = mp >= min_mp
    return ResolutionResult(
        passed=passed,
        width=width,
        height=height,
        megapixels=mp,
        issue="" if passed else f"해상도 부족: {mp}MP (최소 {min_mp}MP 필요)",
    )
