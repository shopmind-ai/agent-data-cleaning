from agent.state import CleaningState


def _parse_price(value) -> float | str | None:
    if value is None:
        return None
    s = str(value).strip().replace("￥", "").replace("$", "").replace(",", "")
    try:
        return float(s)
    except ValueError:
        return s


def _parse_stock(value):
    if isinstance(value, bool):
        return value
    if value is None:
        return None
    s = str(value).strip().lower()
    if s in ("true", "yes", "1"):
        return True
    if s in ("false", "no", "0"):
        return False
    try:
        return int(s)
    except ValueError:
        return value


def _clean_record(record: dict) -> dict:
    cleaned = {}
    for k, v in record.items():
        if isinstance(v, str):
            v = v.strip()
            if v == "":
                v = None
        if k == "price":
            v = _parse_price(v)
        elif k == "stock":
            v = _parse_stock(v)
        cleaned[k] = v
    return cleaned


def rule_clean_node(state: CleaningState) -> CleaningState:
    cleaned = [_clean_record(r) for r in state["raw_data"]]
    return {**state, "rule_cleaned": cleaned}
