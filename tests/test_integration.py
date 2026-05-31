import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    from agent.rule_cleaner import rule_clean_node
    from agent.validator import validator_node

    def fake_invoke(state):
        state = rule_clean_node(state)
        state = {**state, "issues": [], "ai_cleaned": state["rule_cleaned"]}
        state = validator_node(state)
        return state

    mock_graph = MagicMock()
    mock_graph.invoke.side_effect = fake_invoke

    with patch("utils.startup.check_and_init"), \
         patch("utils.startup.log_job"):
        import importlib
        import main as m
        importlib.reload(m)
        m._graph = mock_graph          # inject graph directly, bypassing lifespan
        yield TestClient(m.app)


def test_invoke_returns_cleaned_data_and_report(client):
    resp = client.post("/invoke", json={
        "data": [
            {"name": "  跑步鞋  ", "price": "￥299", "category": "运动鞋", "stock": "10"},
            {"name": "健身手套", "price": "59.0", "category": "健身", "stock": "20"},
        ],
        "data_type": "products",
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "cleaned_data" in body
    assert "report" in body
    assert "usage" in body
    assert body["report"]["total_input"] == 2


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
