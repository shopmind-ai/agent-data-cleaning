from typing import TypedDict


class TokenUsage(TypedDict):
    input_tokens: int
    output_tokens: int


class CleaningState(TypedDict):
    raw_data: list[dict]       # 原始脏数据
    data_type: str             # "products" | "orders" | "customers"
    rule_cleaned: list[dict]   # 规则引擎清洗后
    issues: list[dict]         # LLM 检测到的语义问题
    ai_cleaned: list[dict]     # LLM 修复后
    final_data: list[dict]     # 验证通过的最终数据
    report: dict               # 清洗报告
    usage: TokenUsage          # token 累计
