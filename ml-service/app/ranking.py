"""Conservative hybrid ranking with complete candidate coverage and evidence flags."""
from .baselines import baseline_rankings,rank_scores,validate_features
from .anomaly import detect_anomalies

def rank_snapshot(features, candidate_ids=None, expected_count=None):
    features=validate_features(list(features))
    available={row["asset_id"] for row in features}
    candidates=list(sorted(available)) if candidate_ids is None else list(candidate_ids)
    if any(not isinstance(k,str) or not k.strip() for k in candidates):
        raise ValueError("Invalid candidate identifier")
    if len(candidates)!=len(set(candidates)) or not set(candidates)<=available:
        raise ValueError("Duplicate or unmatched candidate identifier")
    if expected_count is not None and len(candidates)!=expected_count:
        raise ValueError("Candidate count mismatch")
    requested=set(candidates)
    baseline=baseline_rankings(features)
    anomaly=detect_anomalies(features)
    rows=[]
    for item in baseline["engineering"]:
        score=item["engineering_score"]
        ratio=item["loading_score"]
        unusual=anomaly["scores"][item["asset_id"]]
        reasons=list(item["reason_codes"])
        bonus=0.0
        if score is None:
            hybrid=None
        else:
            # Only elevated loading can receive an anomaly bonus; low-load
            # outliers remain telemetry-review signals. At most 15% of headroom.
            gate=min(1.0,max(0.0,(ratio-0.8)/0.4))
            if unusual is not None:
                bonus=0.15*(100-score)*(unusual/100)*gate
            hybrid=score+bonus
            if bonus>0: reasons.append("ELEVATED_LOAD_ANOMALY_BONUS")
            if unusual is not None and ratio<=0.8 and unusual>=90:
                reasons.append("LOW_LOAD_OUTLIER_REVIEW")
            if unusual is None: reasons.append("ANOMALY_UNAVAILABLE")
        rows.append({"asset_id":item["asset_id"],"loading_score":ratio,
                     "engineering_score":score,"anomaly_percentile":unusual,
                     "anomaly_bonus":None if score is None else bonus,
                     "hybrid_score":hybrid,"reason_codes":reasons,
                     "evidence_status":item["evidence_status"],
                     "recommended_review":"data_collection" if score is None else "engineer_triage"})
    fleet=rank_scores(rows,"hybrid_score")
    selected=[{k:v for k,v in row.items() if k!="rank"} for row in fleet if row["asset_id"] in requested]
    candidate_ranking=rank_scores(selected,"hybrid_score")
    return {"model":"engineering_plus_bounded_isolation_forest_v1",
            "score_semantics":"relative_priority_not_failure_probability",
            "model_status":anomaly["status"],"reference_count":anomaly["reference_count"],
            "candidate_count":len(candidates),"unknown_candidates":sum(x["hybrid_score"] is None for x in selected),
            "fleet_ranking":fleet,"candidate_ranking":candidate_ranking,
            "candidate_baselines":{"loading":rank_scores(selected,"loading_score"),
                                   "engineering":rank_scores(selected,"engineering_score")},
            "data_review_queue":[x["asset_id"] for x in fleet if x["hybrid_score"] is None]}
