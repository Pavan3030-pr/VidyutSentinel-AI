"""Independent synthetic oracle. Run against the local packaged demo only."""
from math import isclose
from random import Random
from statistics import median
from sklearn.ensemble import IsolationForest
from collections import defaultdict
import json
from urllib.request import urlopen


def check(rows):
    rng=Random(42)
    fleet={}
    groups=defaultdict(list)
    for i in range(1,1152):
        rating=rng.choice([25,63,100,160,250])
        ratio=max(.04,min(1.85,rng.lognormvariate(-.34,.35)))
        if i%11:
            loading=round(ratio*rating,2)/rating
            groups[rating].append(loading)
            fleet[i]=(rating,loading)
    centers={r:median(v) for r,v in groups.items()}
    inputs=[[v] for r,v in fleet.values()]
    raw=IsolationForest(n_estimators=128,random_state=42,n_jobs=1).fit(inputs).score_samples(inputs)
    expected={}
    for (i,(r,x)),value in zip(fleet.items(),raw):
        if i>329:
            continue
        excess=max(0,x-centers[r])
        base=.8*(100*(x/(x+1)))+.2*(100*(excess/(excess+1)))
        percentile=100*((raw>value).sum()+.5*(raw==value).sum())/len(raw)
        bonus=.15*(100-base)*(percentile/100)*min(1,max(0,(x-.8)/.4))
        expected[f"DEMO-{i:04}"]=(x,base,percentile,bonus,base+bonus)
    order=sorted(expected,key=lambda key:(-expected[key][-1],key))
    missing=[f"DEMO-{i:04}" for i in range(11,330,11)]
    assert [r["asset_id"] for r in rows]==order+missing, "Candidate order differs"
    fields=("loading_score","engineering_score","anomaly_percentile","anomaly_bonus","hybrid_score")
    # Spring exposes the adjustment, while the hosted snapshot also includes its percentile.
    if "anomaly_percentile" not in rows[0]:
        fields=fields[:2]+fields[3:]
        expected={k:v[:2]+v[3:] for k,v in expected.items()}
    for n,row in enumerate(rows,1):
        assert row["rank"]==n
        if row["asset_id"] in missing:
            assert all(row[f] is None for f in fields)
            continue
        for name,val in zip(fields,expected[row["asset_id"]]):
            assert isclose(row[name],val,rel_tol=0,abs_tol=1e-9),(n,name)
    baseline=sorted(expected,key=lambda k:(-expected[k][1],k))
    report=[]
    for k in [1,5,10,15,20,50,329]:
        picks=order[:k]
        report.append(dict(slots=k,selected=len(picks),unfilled=k-len(picks),
                           above_rating=sum(expected[a][0]>1 for a in picks),
                           shared_with_base=len(set(picks)&set(baseline[:k])),
                           workdays=(len(picks)+9)//10))
    return report


if __name__=="__main__":
    with urlopen("http://127.0.0.1:8080/api/v1/transformers",timeout=10) as response:
        data=json.load(response)
    assert data["data_mode"]=="synthetic"
    print(json.dumps(check(data["ranking"]),indent=2))
