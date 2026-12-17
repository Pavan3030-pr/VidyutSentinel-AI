"""Reproducible local evidence for one snapshot. Never publish reports."""
from datetime import date
from hashlib import file_digest
from random import Random
from sklearn import __version__
from .features import build_features
from .ingestion import read_rows
from .ranking import rank_snapshot


def provenance(paths):
    fingerprints = {}
    for name, path in paths.items():
        with path.open("rb") as stream:
            fingerprints[name] = file_digest(stream,"sha256").hexdigest()
    return {"canonical_sha256": fingerprints, "sklearn": __version__}


def quality(loading, features, ids, cutoff):
    known = {r["asset_id"] for r in features}
    latest = {}
    blanks = unmatched = 0
    for row in read_rows(loading, ("asset_id","observed_on","peak_kva")):
        key = row["asset_id"].strip()
        if key not in known:
            unmatched += 1
        elif not row["peak_kva"].strip():
            blanks += 1
        else:
            day = date.fromisoformat(row["observed_on"])
            latest[key] = max(day,latest.get(key,day))
    missing = sum(key not in latest for key in ids)
    stale = sum(key in latest and (cutoff-latest[key]).days > 30 for key in ids)
    return {"missing_candidates": missing, "older_than_30_days": stale,
            "blank_matched_rows": blanks, "unmatched_rows": unmatched,
            "review_required": bool(missing or stale or blanks or unmatched)}


def stability(features, ids, snapshot, budget=20, trials=8):
    """Rebuild peer features and refit the forest after independent load perturbations."""
    if budget < 1 or trials < 1:
        raise ValueError("Invalid scenario")
    def top(snap):
        return [r["asset_id"] for r in snap["candidate_ranking"]
                if r["hybrid_score"] is not None][:budget]
    reference = top(snapshot)
    counts = dict.fromkeys(reference,0)
    changes = []
    rng = Random(42)
    if reference:
        for _ in range(trials):
            assets = []
            for row in sorted(features,key=lambda x:x["asset_id"]):
                ratio, rated = row["loading_ratio"], row["rated_kva"]
                peak = None if ratio is None else ratio*rated*rng.uniform(.95,1.05)
                assets.append(dict(asset_id=row["asset_id"],rated_kva=rated,peak_kva=peak))
            selected = set(top(rank_snapshot(build_features(assets),ids)))
            changes.append(len(set(reference)-selected))
            for key in reference:
                counts[key] += int(key in selected)
    return {"scenario":"independent_uniform_load_plus_minus_5_percent", "seed":42,
            "budget":budget, "trials":len(changes), "times_selected":counts,
            "max_replacements":max(changes,default=None),
            "interpretation":"scenario_sensitivity_only"}
