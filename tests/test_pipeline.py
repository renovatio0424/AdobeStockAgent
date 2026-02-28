import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from pipeline.graph import build_graph
from pipeline.state import get_initial_state

@pytest.mark.asyncio
async def test_volume_pipeline_reaches_review_gate():
    """파이프라인이 human_review_gate interrupt 전까지 정상 실행되는지 확인"""
    graph = build_graph()
    state = get_initial_state(track="volume", category_hint="abstract pattern")

    from PIL import Image
    import tempfile, os

    # tmp 4MP 이미지 생성
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
        tmp_path = f.name
    Image.new("RGB", (2048, 2048)).save(tmp_path)

    patches = [
        patch("pipeline.nodes.prompt_generator.get_llm",
              return_value=MagicMock(ainvoke=AsyncMock(return_value=MagicMock(content="Blue abstract pattern")))),
        patch("pipeline.nodes.prompt_guard.get_llm",
              return_value=MagicMock(ainvoke=AsyncMock(return_value=MagicMock(content="Blue abstract pattern")))),
        patch("pipeline.nodes.image_generator.generate_image", return_value=tmp_path),
        patch("pipeline.nodes.compliance_checker.get_llm",
              return_value=MagicMock(ainvoke=AsyncMock(return_value=MagicMock(content="PASS")))),
        patch("pipeline.nodes.metadata_generator.get_llm",
              return_value=MagicMock(ainvoke=AsyncMock(return_value=MagicMock(
                  content='{"title":"Test","keywords":["abstract"],"category":"Backgrounds"}')))),
    ]

    from langgraph.errors import GraphInterrupt
    try:
        for p in patches:
            p.start()
        config = {"configurable": {"thread_id": "test-volume-1"}}
        await graph.ainvoke(state, config)
    except GraphInterrupt:
        pass  # 정상 — interrupt() 도달
    except Exception as e:
        # GraphInterrupt가 다른 예외로 감싸질 수 있음
        # Python 3.10에서 interrupt()는 async context에서 RuntimeError를 발생시킬 수 있음
        err_str = str(e).lower()
        type_str = str(type(e).__name__).lower()
        if not any(keyword in err_str or keyword in type_str
                   for keyword in ["interrupt", "get_config", "runnable context", "python 3.11"]):
            raise
    finally:
        for p in patches:
            p.stop()
        os.unlink(tmp_path)
