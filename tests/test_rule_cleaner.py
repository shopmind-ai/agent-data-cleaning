def _make_state(records):
    return {
        "raw_data": records, "data_type": "products",
        "rule_cleaned": [], "issues": [], "ai_cleaned": [],
        "final_data": [], "report": {},
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }


def test_strips_whitespace_from_name():
    from agent.rule_cleaner import rule_clean_node
    result = rule_clean_node(_make_state([{"name": "  跑步鞋  ", "price": "299", "category": "鞋", "stock": "10"}]))
    assert result["rule_cleaned"][0]["name"] == "跑步鞋"


def test_normalizes_price_with_rmb_symbol():
    from agent.rule_cleaner import rule_clean_node
    result = rule_clean_node(_make_state([{"name": "x", "price": "￥299.00", "category": "鞋", "stock": "5"}]))
    assert result["rule_cleaned"][0]["price"] == 299.0


def test_normalizes_price_with_dollar_symbol():
    from agent.rule_cleaner import rule_clean_node
    result = rule_clean_node(_make_state([{"name": "x", "price": "$89.99", "category": "outdoor", "stock": "10"}]))
    assert result["rule_cleaned"][0]["price"] == 89.99


def test_normalizes_stock_boolean_string():
    from agent.rule_cleaner import rule_clean_node
    result = rule_clean_node(_make_state([{"name": "x", "price": "10", "category": "y", "stock": "true"}]))
    assert result["rule_cleaned"][0]["stock"] is True


def test_converts_null_stock_to_none():
    from agent.rule_cleaner import rule_clean_node
    result = rule_clean_node(_make_state([{"name": "x", "price": "10", "category": "y", "stock": None}]))
    assert result["rule_cleaned"][0]["stock"] is None


def test_non_numeric_price_kept_as_string():
    from agent.rule_cleaner import rule_clean_node
    result = rule_clean_node(_make_state([{"name": "x", "price": "free", "category": "y", "stock": "5"}]))
    assert result["rule_cleaned"][0]["price"] == "free"
