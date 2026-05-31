from langgraph.graph import StateGraph, START, END
from agent.state import CleaningState
from agent.rule_cleaner import rule_clean_node
from agent.detector import detector_node
from agent.cleaner import cleaner_node
from agent.validator import validator_node


def build_graph():
    g = StateGraph(CleaningState)
    g.add_node("rule_clean", rule_clean_node)
    g.add_node("detect",     detector_node)
    g.add_node("clean",      cleaner_node)
    g.add_node("validate",   validator_node)

    g.add_edge(START,        "rule_clean")
    g.add_edge("rule_clean", "detect")
    g.add_edge("detect",     "clean")
    g.add_edge("clean",      "validate")
    g.add_edge("validate",   END)

    return g.compile()
