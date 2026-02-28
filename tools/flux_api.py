# tools/flux_api.py
import os
import uuid
import requests
import replicate
from config import REPLICATE_API_TOKEN

os.environ["REPLICATE_API_TOKEN"] = REPLICATE_API_TOKEN

FLUX_DEV_MODEL = "black-forest-labs/flux-dev"
DEFAULT_WIDTH = 2048
DEFAULT_HEIGHT = 2048


def generate_image(
    prompt: str,
    output_dir: str,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
) -> str:
    """FLUX Dev로 이미지 생성 후 로컬에 저장. 저장 경로 반환."""
    output = replicate.run(
        FLUX_DEV_MODEL,
        input={
            "prompt": prompt,
            "width": width,
            "height": height,
            "num_inference_steps": 28,
            "guidance": 3.5,
        },
    )
    urls = list(output)
    if not urls:
        raise ValueError("FLUX Dev returned empty output")

    image_url = urls[0]
    response = requests.get(image_url, timeout=30)
    response.raise_for_status()

    os.makedirs(output_dir, exist_ok=True)
    filename = f"generated_{uuid.uuid4().hex[:8]}.png"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, "wb") as f:
        f.write(response.content)

    return filepath
