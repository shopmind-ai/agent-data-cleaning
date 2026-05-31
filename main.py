from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel
from agent.graph import build_graph
from agent.state import CleaningState
from utils.startup import check_and_init, log_job

_graph = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _graph
    check_and_init()
    _graph = build_graph()
    yield


app = FastAPI(title="ShopMind Data Cleaning Agent", version="1.0.0", lifespan=lifespan)


class InvokeRequest(BaseModel):
    data: list[dict]
    data_type: str = "products"


@app.post("/invoke")
def invoke(req: InvokeRequest):
    state: CleaningState = {
        "raw_data": req.data,
        "data_type": req.data_type,
        "rule_cleaned": [],
        "issues": [],
        "ai_cleaned": [],
        "final_data": [],
        "report": {},
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }
    result = _graph.invoke(state)
    usage = result.get("usage", {"input_tokens": 0, "output_tokens": 0})
    log_job(
        data_type=req.data_type,
        input_count=len(req.data),
        output_count=len(result["final_data"]),
        issues_found=len(result.get("issues", [])),
        usage=usage,
    )
    return {
        "cleaned_data": result["final_data"],
        "report": result["report"],
        "usage": usage,
    }


@app.get("/health")
def health():
    return {"status": "ok", "service": "agent-data-cleaning"}
