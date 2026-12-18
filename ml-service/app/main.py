"""Public demonstration uses only generated data. No utility upload endpoint."""
from functools import lru_cache
from random import Random
from datetime import date
from tempfile import TemporaryDirectory
from pathlib import Path
from .notes import analyze_notes
from fastapi import FastAPI, HTTPException
from .features import build_features
from .ranking import rank_snapshot
from .validation import sensitivity

app = FastAPI(title="VidyutSentinel AI", version="0.2.0")


def example_history():
    rng = Random(81)
    phrases = ["Loose connection", "Oil leak", "No overheating", "Bushing checked",
               "Overload", "Water ingress", "No oil leak", "Scheduled check", ""]
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/"events.csv"
        with path.open("w",encoding="utf-8") as stream:
            stream.write("notification_id,observed_on,event_type,work_note\n")
            for i in range(126):
                kind = rng.choice(["preventive","corrective","breakdown"])
                stream.write(f"N{i},2026-04-{i%30+1:02d},{kind},{rng.choice(phrases)}\n")
        return analyze_notes(path,date(2026,5,31))


@lru_cache(maxsize=1)
def demo():
    rng = Random(42)
    assets = []
    for i in range(1, 1152):
        rating = rng.choice([25, 63, 100, 160, 250])
        fraction = min(1.85, max(.04, rng.lognormvariate(-.34,.35)))
        assets.append({"asset_id": f"DEMO-{i:04}", "rated_kva": rating,
                       "peak_kva": None if i % 11 == 0 else round(rating*fraction,2)})
    result = rank_snapshot(build_features(assets), [x["asset_id"] for x in assets[:329]], 329)
    return {"data_mode": "synthetic", "fleet_notes": example_history(), "candidate_count": result["candidate_count"],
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
