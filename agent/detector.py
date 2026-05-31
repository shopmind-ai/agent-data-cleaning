import json
from agent.state import CleaningState
from config import get_llm
from utils.usage import accumulate

_PROMPT = """你是一名电商平台的数据质量专家。
分析以下商品记录，识别数据质量问题。

重点检查：
1. 重复商品（名称相似但 SKU 不同）
2. 分类名称不统一（如"鞋子"和"运动鞋"可能是同一类）
3. 价格异常（为0、负数、或文字描述）
4. 必填字段缺失（name、price、category）
5. 中英文混用导致的重复（同一商品的中英文版本）

数据：
{data}

只返回 JSON 数组，不要有任何解释或 markdown：
[{{"record_index": 0, "field": "category", "issue": "具体问题描述", "severity": "high|medium|low"}}]

如果没有问题，返回空数组 []。"""


def detector_node(state: CleaningState) -> CleaningState:
    llm = get_llm()
    data_str = json.dumps(state["rule_cleaned"], ensure_ascii=False, indent=2)
    resp = llm.invoke(_PROMPT.format(data=data_str))
    usage = accumulate(state, resp)

    try:
        raw = resp.content.strip().strip("```json").strip("```").strip()
        issues = json.loads(raw)
        if not isinstance(issues, list):
            issues = []
    except (json.JSONDecodeError, ValueError):
        issues = []

    return {**state, "issues": issues, "usage": usage}
