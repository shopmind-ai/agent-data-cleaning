from agent.state import CleaningState


def _is_valid(record: dict) -> tuple[bool, str]:
    name = record.get("name")
    if not name or str(name).strip() == "":
        return False, "name is empty"
    price = record.get("price")
    try:
        if float(price) <= 0:
            return False, f"price {price} is not positive"
    except (TypeError, ValueError):
        return False, f"price '{price}' is not numeric"
    if not record.get("category"):
        return False, "category is empty"
    return True, ""


def validator_node(state: CleaningState) -> CleaningState:
    source = state["ai_cleaned"] if state["ai_cleaned"] else state["rule_cleaned"]
    valid, invalid, errors = [], [], []

    for i, record in enumerate(source):
        ok, reason = _is_valid(record)
        if ok:
            valid.append(record)
        else:
            invalid.append(record)
            errors.append({"record_index": i, "reason": reason})

    report = {
        "total_input": len(state["raw_data"]),
        "after_rule_clean": len(state["rule_cleaned"]),
        "issues_detected": len(state["issues"]),
        "valid_count": len(valid),
        "invalid_count": len(invalid),
        "validation_errors": errors,
    }
    return {**state, "final_data": valid, "report": report}
