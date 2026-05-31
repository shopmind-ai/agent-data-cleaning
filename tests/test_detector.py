from unittest.mock import patch, MagicMock


def _make_state(rule_cleaned):
    return {
        "raw_data": rule_cleaned, "data_type": "products",
        "rule_cleaned": rule_cleaned, "issues": [], "ai_cleaned": [],
        "final_data": [], "report": {},
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }


def test_detector_returns_issues_list():
    from agent.detector import detector_node
    mock_resp = MagicMock()
    mock_resp.content = '[{"record_index": 0, "field": "category", "issue": "inconsistent", "severity": "medium"}]'
    mock_resp.usage_metadata = {"input_tokens": 100, "output_tokens": 30}

    with patch("agent.detector.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = detector_node(_make_state([{"name": "跑步鞋", "price": 299.0, "category": "鞋子", "stock": True}]))

    assert isinstance(result["issues"], list)
    assert len(result["issues"]) == 1
    assert result["issues"][0]["field"] == "category"


def test_detector_handles_invalid_json_gracefully():
    from agent.detector import detector_node
    mock_resp = MagicMock()
    mock_resp.content = "sorry I cannot help with that"
    mock_resp.usage_metadata = {"input_tokens": 50, "output_tokens": 10}

    with patch("agent.detector.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = detector_node(_make_state([{"name": "test", "price": 10.0, "category": "test", "stock": 5}]))

    assert result["issues"] == []


def test_detector_accumulates_token_usage():
    from agent.detector import detector_node
    mock_resp = MagicMock()
    mock_resp.content = "[]"
    mock_resp.usage_metadata = {"input_tokens": 200, "output_tokens": 50}

    with patch("agent.detector.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        state = _make_state([])
        state["usage"] = {"input_tokens": 100, "output_tokens": 20}
        result = detector_node(state)

    assert result["usage"]["input_tokens"] == 300
    assert result["usage"]["output_tokens"] == 70
