from rules.adobe_stock_rules import validate_prompt, classify_asset_type

def test_validate_prompt_blocks_artist_name():
    result = validate_prompt("A painting in the style of Van Gogh")
    assert result["passed"] is False
    assert len(result["violations"]) > 0

def test_validate_prompt_blocks_real_person():
    result = validate_prompt("Portrait of Elon Musk")
    assert result["passed"] is False

def test_validate_prompt_blocks_fictional_character():
    result = validate_prompt("Spider-Man swinging through city")
    assert result["passed"] is False

def test_validate_prompt_blocks_brand():
    result = validate_prompt("Apple logo on a table")
    assert result["passed"] is False

def test_validate_prompt_passes_clean_prompt():
    result = validate_prompt("Abstract blue geometric pattern on white background")
    assert result["passed"] is True
    assert result["violations"] == []

def test_classify_photorealistic_as_photo():
    assert classify_asset_type("photorealistic office scene with people working") == "photo"

def test_classify_abstract_as_illustration():
    assert classify_asset_type("abstract geometric pattern colorful digital art") == "illustration"
