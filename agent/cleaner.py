import json
from agent.state import CleaningState
from config import get_llm
from utils.usage import accumulate

_PROMPT = """你是一名电商数据清洗专家。
根据以下问题列表，修复商品数据中的错误。

原始数据：
{data}

发现的问题：
{issues}

要求：
1. 只修复问题列表中明确指出的问题
2. 保留所有原始字段
3. 将重复商品合并为一条记录（保留信息更完整的那条）
4. 统一分类名称（使用中文标准分类名）
5. 只返回 JSON 数组，不要有任何解释"""


def cleaner_node(state: CleaningState) -> CleaningState:
    if not state["issues"]:
        return {**state, "ai_cleaned": state["rule_cleaned"]}

    llm = get_llm()
    data_str = json.dumps(state["rule_cleaned"], ensure_ascii=False, indent=2)
    issues_str = json.dumps(state["issues"], ensure_ascii=False, indent=2)
    resp = llm.invoke(_PROMPT.format(data=data_str, issues=issues_str))
    usage = accumulate(state, resp)

    try:
        raw = resp.content.strip().strip("```json").strip("```").strip()
        ai_cleaned = json.loads(raw)
        if not isinstance(ai_cleaned, list):
            ai_cleaned = state["rule_cleaned"]
    except (json.JSONDecodeError, ValueError):
        ai_cleaned = state["rule_cleaned"]

    return {**state, "ai_cleaned": ai_cleaned, "usage": usage}
