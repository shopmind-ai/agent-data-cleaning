def _make_state(ai_cleaned):
    return {
        "raw_data": ai_cleaned, "data_type": "products",
        "rule_cleaned": ai_cleaned, "issues": [],
        "ai_cleaned": ai_cleaned, "final_data": [], "report": {},
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }


def test_valid_record_passes():
    from agent.validator import validator_node
    result = validator_node(_make_state([{"name": "跑步鞋", "price": 299.0, "category": "运动鞋", "stock": 10}]))
    assert len(result["final_data"]) == 1
    assert result["report"]["valid_count"] == 1
    assert result["report"]["invalid_count"] == 0


def test_record_with_empty_name_is_invalid():
    from agent.validator import validator_node
    result = validator_node(_make_state([{"name": None, "price": 199.0, "category": "运动", "stock": 10}]))
    assert result["report"]["invalid_count"] == 1
    assert len(result["final_data"]) == 0


def test_record_with_zero_price_is_invalid():
    from agent.validator import validator_node
    result = validator_node(_make_state([{"name": "商品A", "price": 0.0, "category": "test", "stock": 5}]))
    assert result["report"]["invalid_count"] == 1


def test_report_contains_change_summary():
    from agent.validator import validator_node
    result = validator_node(_make_state([
        {"name": "商品A", "price": 100.0, "category": "运动", "stock": 5},
        {"name": None, "price": 50.0, "category": "运动", "stock": 3},
    ]))
    assert "valid_count" in result["report"]
    assert "invalid_count" in result["report"]
    assert "total_input" in result["report"]
