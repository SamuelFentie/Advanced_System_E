import pytest
from src.validator import validate_c_star_assertion, extract_assertion
from src.translator import DocCheckTranslator

# --- Unit Tests for Validator ---

def test_validator_valid_cases():
    assert validate_c_star_assertion("assert(result >= 0);") is True
    assert validate_c_star_assertion("assert(x == y);") is True
    assert validate_c_star_assertion("assert(forall i: 0 <= i < n ==> a[i] > 0);") is True

def test_validator_invalid_cases():
    # Missing semicolon
    assert validate_c_star_assertion("assert(result >= 0)") is False
    # Conversational filler
    assert validate_c_star_assertion("The answer is assert(x > 0);") is False
    # Unbalanced parentheses
    assert validate_c_star_assertion("assert(x > 0;") is False

def test_extraction_logic():
    raw_llm_output = "Sure! Here is your code:\nassert(result != 0);\nHope this helps!"
    assert extract_assertion(raw_llm_output) == "assert(result != 0);"

# --- Integration Test for Translator (Mocked) ---

def test_translator_api_call(mocker):
    # This simulates a successful response from OpenRouter without calling the web
    mock_post = mocker.patch("requests.post")
    mock_post.return_value.json.return_value = {
        "choices": [{"message": {"content": "assert(result >= 0);"}}]
    }

    translator = DocCheckTranslator("data/few_shot_examples.json")
    result = translator.translate("int f() { return 1; }", "always positive")
    
    assert result == "assert(result >= 0);"
    mock_post.assert_called_once()
