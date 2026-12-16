"""Deterministic features from validated, cutoff-filtered asset records."""
from math import isfinite
from statistics import median
from collections import defaultdict

def build_features(assets):
    groups = defaultdict(list)
    seen = set()
    for a in assets:
        key, rating, peak = a["asset_id"], a["rated_kva"], a["peak_kva"]
        if not key or key in seen:
            raise ValueError("Invalid or duplicate asset ID")
        seen.add(key)
        if not isfinite(rating) or rating <= 0:
            raise ValueError("Invalid rating")
        if peak is not None:
            if not isfinite(peak) or peak < 0 or not isfinite(peak/rating):
                raise ValueError("Invalid peak")
            groups[rating].append(peak/rating)
    centers = {k: median(v) for k,v in groups.items() if len(v)>=3}
    result = []
    for a in sorted(assets, key=lambda a:a["asset_id"]):
        rating, peak = a["rated_kva"], a["peak_kva"]
        ratio = None if peak is None else peak/rating
        center = centers.get(rating)
        result.append({"asset_id":a["asset_id"], "rated_kva":rating,
                       "loading_ratio":ratio, "loading_missing":int(ratio is None),
                       "overload_excess":None if ratio is None else max(0.0,ratio-1),
                       "peer_count":len(groups.get(rating,[])),
                       "peer_median_delta":None if ratio is None or center is None else ratio-center})
    return result
