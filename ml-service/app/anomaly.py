"""Snapshot-relative unsupervised loading anomaly detection, not failure prediction."""
from bisect import bisect_left,bisect_right
from math import isfinite
from sklearn.ensemble import IsolationForest
from .baselines import validate_features

MIN_OBSERVED=20
SEED=42

def detect_anomalies(features):
    features=validate_features(list(features))
    known=sorted((row for row in features if row["loading_ratio"] is not None),
                 key=lambda row:row["asset_id"])
    result={row["asset_id"]:None for row in features}
    status="insufficient_reference"
    if len(known)<MIN_OBSERVED:
        return {"status":status,"reference_count":len(known),"scores":result}
    values=[row["loading_ratio"] for row in known]
    if len(set(values))<2:
        return {"status":"constant_reference","reference_count":len(known),"scores":result}
    # One measured input, normalized for transformer rating. Do not impute missing loads.
    X=[[x] for x in values]
    model=IsolationForest(n_estimators=128,max_samples=min(256,len(known)),
                          contamination="auto",random_state=SEED,n_jobs=1)
    model.fit(X)
    raw=[float(-s) for s in model.score_samples(X)]
    if not all(isfinite(x) for x in raw):
        raise ValueError("Nonfinite anomaly score")
    ordered=sorted(raw)
    if ordered[0]==ordered[-1]:
        return {"status":"constant_model_score","reference_count":len(known),"scores":result}
    # Empirical midrank percentile, includes ties; higher means more unusual.
    for row,value in zip(known,raw):
        left,right=bisect_left(ordered,value),bisect_right(ordered,value)
        result[row["asset_id"]]=100*(left+right)/(2*len(raw))
    return {"status":"fitted_snapshot","reference_count":len(known),"scores":result}
