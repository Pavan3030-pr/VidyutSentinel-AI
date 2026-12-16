"""Aggregate quality audit; no identifiers in report."""
from collections import Counter
from statistics import median
from math import isfinite

def audit_assets(assets, ingestion_audit):
    ids = [a["asset_id"] for a in assets]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate asset IDs")
    ratios = []
    ratings = Counter()
    for a in assets:
        rating, peak = a["rated_kva"], a["peak_kva"]
        if not isfinite(rating) or rating <= 0:
            raise ValueError("Invalid rating")
        ratings[str(rating)] += 1
        if peak is not None:
            if not isfinite(peak) or peak < 0:
                raise ValueError("Invalid peak")
            ratios.append(peak / rating)
    n, matched = len(assets), len(ratios)
    if ingestion_audit["assets"] != n or ingestion_audit["matched_assets"] != matched:
        raise ValueError("Inconsistent ingestion counts")
    return {"assets": n, "matched": matched, "missing_loading": n-matched,
            "coverage": matched/n if n else None,
            "unmatched_observations": ingestion_audit["unmatched_observations"],
            "rating_counts": dict(sorted(ratings.items())),
            "loading_ratio": {"min": min(ratios), "median": median(ratios), "max": max(ratios)} if ratios else None,
            "above_rating": sum(x > 1 for x in ratios)}
