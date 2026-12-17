"""Transparent inspection-priority baselines, not failure probabilities."""
from math import isfinite

def validate_features(features):
    seen = set()
    for row in features:
        key = row["asset_id"]
        ratio = row["loading_ratio"]
        delta = row.get("peer_median_delta")
        if not isinstance(key, str) or not key.strip() or key in seen:
            raise ValueError("Invalid or duplicate asset ID")
        seen.add(key)
        if ratio is not None and (not isfinite(ratio) or ratio < 0):
            raise ValueError("Invalid load ratio")
        if delta is not None and (ratio is None or not isfinite(delta)):
            raise ValueError("Invalid peer delta")
    return features

def rank_scores(rows, score_key):
    """Null means unknown. Unknowns have a separate review queue, not a low score."""
    def key(row):
        score = row[score_key]
        return (score is None, -(score or 0), row["asset_id"])
    return [{**row, "rank": i} for i, row in enumerate(sorted(rows, key=key), 1)]

def _bounded(x):
    return 100 * (x / (1 + x))

def baseline_rankings(features):
    features = validate_features(list(features))
    rows = []
    for row in features:
        ratio, delta = row["loading_ratio"], row.get("peer_median_delta")
        reasons = []
        if ratio is None:
            reasons.append("LOADING_UNKNOWN")
            engineering = None
        else:
            if ratio > 1:
                reasons.append("PEAK_ABOVE_RATING")
            if delta is not None and delta > 0:
                reasons.append("ABOVE_RATING_GROUP_MEDIAN")
            if delta is None:
                reasons.append("PEER_BENCHMARK_UNAVAILABLE")
            if not reasons:
                reasons.append("NO_ELEVATED_LOADING_INDICATOR")
            # A transparent heuristic, never a calibrated probability.
            engineering = _bounded(ratio)
            if delta is not None:
                engineering = 0.8 * engineering + 0.2 * _bounded(max(0, delta))
        rows.append({"asset_id": row["asset_id"], "loading_score": ratio,
                     "engineering_score": engineering, "reason_codes": reasons,
                     "evidence_status": "unknown" if ratio is None else "observed"})
    return {"loading": rank_scores(rows, "loading_score"),
            "engineering": rank_scores(rows, "engineering_score")}
