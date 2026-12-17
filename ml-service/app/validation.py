"""Compare locked rankings with explicitly verified, complete future outcomes."""
from datetime import date
from math import log2
from .ingestion import read_rows
from .baselines import rank_scores


def metrics(order, labels, k, *, unknown=frozenset()):
    if k <= 0 or len(order) != len(set(order)) or set(order) != set(labels):
        raise ValueError("Ranking must cover exactly the evaluation cohort")
    if any(v not in (0, 1) for v in labels.values()):
        raise ValueError("Binary outcomes required")
    if not unknown.issubset(labels):
        raise ValueError("Unknown IDs must belong to the evaluation cohort")
    top = [key for key in order if key not in unknown][:k]
    positives = sum(labels.values())
    hits = sum(labels[i] for i in top)
    dcg = sum(labels[key] / log2(i+2) for i, key in enumerate(top))
    ideal = sum(1 / log2(i+2) for i in range(min(k, positives)))
    return dict(inspected=len(top), positives=positives, hits=hits,
                unscored=len(unknown), unscored_positives=sum(labels[i] for i in unknown),
                unfilled_slots=k-len(top),
                precision=hits/len(top) if top else None,
                recall=hits/positives if positives else None,
                ndcg=dcg/ideal if ideal else None)


def evaluate(snapshot, path, cutoff, k=20):
    if path is None:
        return {"status": "unavailable_without_verified_outcomes"}
    labels = {}
    windows = set()
    fields = ("asset_id", "window_start", "window_end", "breakdown", "link_verified")
    for row in read_rows(path, fields):
        key = row["asset_id"].strip()
        start, end = (date.fromisoformat(row[x]) for x in fields[1:3])
        if (not key or key in labels or start <= cutoff or end < start
                or row["link_verified"] != "1" or row["breakdown"] not in ("0", "1")):
            raise ValueError("Invalid, unverified or overlapping outcomes")
        windows.add((start, end))
        labels[key] = int(row["breakdown"])
    if len(windows) != 1:
        raise ValueError("Require one common outcome window")
    ranks = dict(snapshot["candidate_baselines"], hybrid=snapshot["candidate_ranking"])
    unknown = {row["asset_id"] for row in ranks["hybrid"]
               if row.get("evidence_status") == "unknown"}
    budgets = sorted({5, 10, 20, 50, k})
    by_budget = {
        str(budget): {
            name: metrics([x["asset_id"] for x in rows], labels, budget, unknown=unknown)
            for name, rows in ranks.items()
        }
        for budget in budgets
    }
    scores = by_budget[str(k)]
    deltas = {}
    for name, baseline in scores.items():
        if name == "hybrid":
            continue
        deltas[name] = {key: None if baseline[key] is None else scores["hybrid"][key]-baseline[key]
                        for key in ("hits","precision","recall","ndcg")}
    status = "evaluated" if sum(labels.values()) else "no_breakdowns"
    if len(unknown) == len(labels):
        status = "no_scored_candidates"
    return {"hybrid_minus_baseline": deltas, "status": status, "by_budget": by_budget,
            "window": [x.isoformat() for x in windows.pop()], "k": k, "scores": scores}


def sensitivity(snapshot, k=20):
    """Perturb anomaly weight while holding the fitted reference fixed."""
    rows = snapshot["candidate_ranking"]
    if k <= 0:
        raise ValueError("Positive budget required")
    rows = [row for row in rows if row["engineering_score"] is not None]
    reference = {r["asset_id"] for r in rows[:k]}
    result = {}
    for weight in (0, .075, .15, .30):
        altered = [dict(r, index=None if r["engineering_score"] is None else
                        r["engineering_score"] + r["anomaly_bonus"] * (weight/.15))
                   for r in rows]
        order = rank_scores(altered, "index")
        selected = {r["asset_id"] for r in order[:k]}
        result[str(weight)] = {"top_k_replaced": len(reference - selected),
                               "max_rank_change": max((abs(a["rank"]-b["rank"]) for a,b in
                                   zip(sorted(rows,key=lambda x:x["asset_id"]),
                                       sorted(order,key=lambda x:x["asset_id"]))),default=0)}
    return {"budget": k, "selected": len(reference), "anomaly_weights": result}
