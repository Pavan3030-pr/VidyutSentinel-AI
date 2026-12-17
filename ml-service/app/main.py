"""Public demonstration uses only generated data. No utility upload endpoint."""
from functools import lru_cache
from fastapi import FastAPI, HTTPException
from .features import build_features
from .ranking import rank_snapshot
from .validation import sensitivity

app = FastAPI(title="VidyutSentinel AI", version="0.2.0")


@lru_cache(maxsize=1)
def demo():
    assets = [{"asset_id": f"DEMO-{i:04}", "rated_kva": 100,
               "peak_kva": None if i % 11 == 0 else (37*i) % 151} for i in range(1, 1152)]
    result = rank_snapshot(build_features(assets), [x["asset_id"] for x in assets[:329]], 329)
    return {"data_mode": "synthetic", "candidate_count": result["candidate_count"],
            "model_status": result["model_status"], "unknown": result["unknown_candidates"],
            "sensitivity": sensitivity(result), "ranking": result["candidate_ranking"]}


@app.get("/health")
def health():
    return {"status": "ok", "data_mode": "synthetic", "model_ready": False,
            "demo_ready": demo.cache_info().currsize > 0}


@app.get("/demo/ranking")
def ranking(limit: int = 20):
    if not 1 <= limit <= 329:
        raise HTTPException(422, "Limit must be between 1 and 329")
    data = demo()
    return {**data, "ranking": data["ranking"][:limit]}
