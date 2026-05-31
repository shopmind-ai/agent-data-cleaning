from unittest.mock import patch, MagicMock
import json


def _make_state(rule_cleaned, issues):
    return {
        "raw_data": rule_cleaned, "data_type": "products",
        "rule_cleaned": rule_cleaned, "issues": issues,
        "ai_cleaned": [], "final_data": [], "report": {},
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }


def test_cleaner_skips_when_no_issues():
    from agent.cleaner import cleaner_node
    data = [{"name": "跑步鞋", "price": 299.0, "category": "运动鞋", "stock": 10}]
    result = cleaner_node(_make_state(data, []))
    assert result["ai_cleaned"] == data


def test_cleaner_returns_fixed_data():
    from agent.cleaner import cleaner_node
    cleaned = [{"name": "跑步鞋", "price": 299.0, "category": "鞋子", "stock": 10}]
    issues = [{"record_index": 0, "field": "category", "issue": "should be 运动鞋", "severity": "medium"}]
    fixed = [{"name": "跑步鞋", "price": 299.0, "category": "运动鞋", "stock": 10}]

    mock_resp = MagicMock()
    mock_resp.content = json.dumps(fixed, ensure_ascii=False)
    mock_resp.usage_metadata = {"input_tokens": 200, "output_tokens": 80}

    with patch("agent.cleaner.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = cleaner_node(_make_state(cleaned, issues))

    assert result["ai_cleaned"][0]["category"] == "运动鞋"
