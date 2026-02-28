from pipeline.state import get_initial_state

def test_initial_state_volume_track():
    state = get_initial_state(track="volume", category_hint="abstract patterns")
    assert state["track"] == "volume"
    assert state["category_hint"] == "abstract patterns"
    assert state["regeneration_count"] == 0
    assert state["revision_history"] == []
    assert state["is_ai_generated"] is True

def test_initial_state_premium_track():
    state = get_initial_state(track="premium", category_hint="futuristic city")
    assert state["track"] == "premium"

def test_initial_state_defaults():
    state = get_initial_state()
    assert state["track"] == "volume"
    assert state["review_status"] == "pending"
    assert state["compliance_passed"] is False
