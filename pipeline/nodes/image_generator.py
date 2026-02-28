from config import GENERATED_IMAGES_DIR
from tools.flux_api import generate_image
from pipeline.state import ImagePipelineState


async def image_generator_node(state: ImagePipelineState) -> ImagePipelineState:
    prompt = state["guarded_prompt"]
    try:
        image_path = generate_image(prompt=prompt, output_dir=GENERATED_IMAGES_DIR)
        return {**state, "image_path": image_path, "error": None}
    except Exception as e:
        return {**state, "error": f"이미지 생성 실패: {e}"}
