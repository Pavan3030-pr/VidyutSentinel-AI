"""Rolling checks for repeat notifications, using training history alone."""
from datetime import timedelta


def replay(events, cutoff, scorer):
    folds = []
    # Never use the future list of prediction candidates to define past cohorts.
    for offset in (60, 30, 0):
        end = cutoff - timedelta(days=offset)
        split = end - timedelta(days=30)
        past = {k: {d:w for d,w in days.items() if d <= split}
                for k,days in events.items()}
        past = {k:v for k,v in past.items() if v}
        if len(past) <= 20:
            continue
        active = {k for k in past if any(split < d <= end for d in events[k])}
        if not active:
            continue
        ranked, model = scorer(set(past), past, {}, split)
        recent = sorted(past, key=lambda k: ((split-max(past[k])).days,k))
        base = sorted(ranked, key=lambda r: (-r['engineering_score'],r['asset_id']))
        def hits(keys):
            return len(set(keys[:20]) & active)
        folds.append(dict(start=(split+timedelta(days=1)).isoformat(), end=end.isoformat(),
                          eligible=len(past), active=len(active), model=model,
                          recent=hits(recent), weighted=hits([r['asset_id'] for r in base]),
                          hybrid=hits([r['asset_id'] for r in ranked])))
    return folds
