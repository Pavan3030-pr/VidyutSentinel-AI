"""Evaluate a previously saved history report without reopening any source partition."""
from datetime import date
from hashlib import sha256
import json
from .baselines import rank_scores
from .rank_local import outside_repository
from .validation import evaluate


def seal(payload):
    content={k:payload[k] for k in ("ranking","cutoff","forecast_window")}
    return sha256(json.dumps(content,sort_keys=True,allow_nan=False).encode()).hexdigest()


def assess(report, outcomes):
    payload=json.loads(outside_repository(report).read_text(encoding="utf-8"))
    if not payload.get("history_mode") or not payload.get("forecast_window"):
        raise ValueError("A saved history report with a forecast window is required.")
    if payload.get("ranking_digest")!=seal(payload):
        raise ValueError("Ranking changed or missing checksum. Use the original saved report.")
    rows=payload["ranking"]
    if len(rows)!=329 or rows!=rank_scores(rows,"hybrid_score"):
        raise ValueError("Unexpected ranking order or candidate count.")
    snapshot=dict(candidate_ranking=rows,
                  candidate_baselines={"base":rank_scores(rows,"engineering_score")})
    result=evaluate(snapshot,outside_repository(outcomes),date.fromisoformat(payload["cutoff"]))
    if result["window"]!=payload["forecast_window"]:
        raise ValueError("Outcome dates must match the original forecast window.")
    payload["evaluation"]=result
    return payload
