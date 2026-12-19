"""Rolling checks for repeat notifications, using training history alone."""
from datetime import timedelta
from math import log2


def metrics(keys, active, k):
    if k<=0:
        raise ValueError('Budget must be positive')
    if len(set(keys))!=len(keys):
        raise ValueError('Duplicate ranked identities')
    selected=keys[:k]
    hits=sum(key in active for key in selected)
    dcg=sum(1/log2(i+2) for i,key in enumerate(selected) if key in active)
    ideal=sum(1/log2(i+2) for i in range(min(k,len(active))))
    return dict(k=k, selected=len(selected), hits=hits, precision=hits/len(selected) if selected else None, recall=hits/len(active) if active else None, ndcg=dcg/ideal if ideal else None)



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
            folds.append(dict(start=(split+timedelta(days=1)).isoformat(),end=end.isoformat(),eligible=len(past),active=0,skip_reason='Insufficient historical cohort',benchmark={}))
            continue
        active = {k for k in past if any(split < d <= end for d in events[k])}
        if not active:
            folds.append(dict(start=(split+timedelta(days=1)).isoformat(),end=end.isoformat(),eligible=len(past),active=0,skip_reason='No observed repeat notifications',benchmark={}))
            continue
        ranked, model = scorer(set(past), past, {}, split)
        recent = sorted(past, key=lambda k: ((split-max(past[k])).days,k))
        base = sorted(ranked, key=lambda r: (-r['engineering_score'],r['asset_id']))
        def hits(keys):
            return len(set(keys[:20]) & active)
        rankings={'recent':recent,'weighted':[r['asset_id'] for r in base],'hybrid':[r['asset_id'] for r in ranked], 'frequency':sorted(past,key=lambda k:(-len(past[k]),k))}
        # Fixed challenger, not tuned on observed outcomes.
        frequency=rankings['frequency']
        position={key:i for i,key in enumerate(frequency)}
        hybrid_position={key:i for i,key in enumerate(rankings['hybrid'])}
        rankings['frequency_blend']=sorted(past,key=lambda key:(.75*position[key]+.25*hybrid_position[key],key))
        # Fixed exposure-normalized challenger; only past dates are used.
        rankings['activity_rate']=sorted(past,key=lambda key:(-len(past[key])/max(30,(split-min(past[key])).days+1),key))
        benchmark={name:[metrics(keys,active,k) for k in (5,10,20,50)] for name,keys in rankings.items()}
        winner=max(benchmark,key=lambda name:benchmark[name][2]['ndcg'])
        folds.append(dict(winner=winner,benchmark=benchmark,start=(split+timedelta(days=1)).isoformat(), end=end.isoformat(),
                          eligible=len(past), active=len(active), model=model,
                          recent=hits(recent), weighted=hits([r['asset_id'] for r in base]),
                          hybrid=hits([r['asset_id'] for r in ranked])))
    return folds


def selection_policy(folds):
    """Report exploratory evidence; never promote on the same tuning windows."""
    eligible=[f for f in folds if f.get("benchmark")]
    methods=sorted(set.intersection(*(set(f["benchmark"]) for f in eligible))) if eligible else []
    averages={m:sum(f["benchmark"][m][2]["ndcg"] for f in eligible)/len(eligible) for m in methods}
    leader=max(averages,key=averages.get) if averages else None
    return dict(status="independent_validation_required",production="hybrid",exploratory_leader=leader,
                eligible_windows=len(eligible),positive_proxy_events=sum(f["active"] for f in eligible),
                mean_ndcg_at_20=averages,
                reason="Do not promote a challenger using the same exploratory windows. Compare frozen methods on independently verified outcomes.")
