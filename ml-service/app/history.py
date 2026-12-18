"""Private history-first ranking. Never infer masked identities from display names."""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from math import isfinite
from pathlib import Path
import json
import re

import pyarrow.parquet as pq
from sklearn.ensemble import IsolationForest

from .baselines import rank_scores
from .notes import mention_status
from .rank_local import CUTOFF
from .replay import replay

def day(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return datetime.fromisoformat(str(value).strip().replace("Z","+00:00")).date()


def identifier(value):
    if value is None or isinstance(value,(bool,float,bytes)) or not str(value).strip():
        raise ValueError("Expected non-empty text or integer IDs")
    return str(value).strip()


def find(names, pattern, required=True):
    matches=[k for k in names if re.fullmatch(pattern,k,re.I)]
    if len(matches)==1:
        return matches[0]
    if required:
        raise ValueError("No unambiguous match for "+pattern)
    return None


def read(path, fields):
    with pq.ParquetFile(path) as table:
        for batch in table.iter_batches(columns=list(dict.fromkeys(fields)),batch_size=4096):
            yield from batch.to_pylist()


def kind(value):
    raw=str(value or "").strip().lower()
    for label in ("preventive","corrective","breakdown"):
        if re.search(r"\b"+label+r"\b",raw):
            return label
    return "unclassified"


def score(ids,events,loads,cutoff):
    # One feature record per candidate. Repeated notifications on a day
    # are retained in the audit but only the strongest counts toward burden.
    result=[]
    features=[]
    for key in sorted(ids):
        days=events.get(key,{})
        load=loads.get(key)
        age=min(((cutoff-d).days for d in days),default=None)
        burden=sum(w*2**(-((cutoff-d).days/90)) for d,w in sorted(days.items()))
        pressure=burden/(1+burden)
        if load is None and age is None:
            base=None
        else:
            base=100*pressure if load is None else 100*(.65*pressure+.35*load/(1+load))
        row=dict(asset_id=key,history_days=len(days),last_days=age,loading_score=load,
                 engineering_score=base,anomaly_bonus=None if base is None else 0.,
                 hybrid_score=base,evidence_status="unknown" if base is None else "observed",
                 reason_codes=[],recommended_review="data_collection" if base is None else "engineer_triage")
        if age is not None:
            features.append((row,[len(days),age,burden]))
        result.append(row)
    status="insufficient_reference"
    if len(features)>=20 and len({tuple(x) for _,x in features})>1:
        x=[v for _,v in features]
        model=IsolationForest(n_estimators=128,random_state=42,n_jobs=1).fit(x)
        raw=-model.score_samples(x)
        for (row,v),val in zip(features,raw):
            # Low activity alone cannot earn a bonus.
            pct=float((raw<val).mean())
            bonus=.10*(100-row["engineering_score"])*pct*min(1.,v[2]/2)
            row["anomaly_bonus"]=bonus
            row["hybrid_score"]+=bonus
        status="fitted_snapshot"
    return rank_scores(result,"hybrid_score"),status


def prepare(paths):
    # Only literal training and candidate partitions. No validation inputs.
    group=lambda part:[p for p in paths if p.parent.name==part]
    if len(group("train"))!=1 or len(group("test"))!=1:
        return None
    train,test=group("train")[0],group("test")[0]
    tnames=pq.read_schema(train).names
    cnames=pq.read_schema(test).names
    common=set(tnames)&set(cnames)
    asset=find(common,r"(?:.*_)?(?:maint|maintenance|asset|transformer)_id",False)
    if not asset:
        return None
    when=find(tnames,r"(?:notif(?:ication)?_date|observed_on|event_date)")
    category=find(tnames,r"(?:notif(?:ication)?|event)_type")
    note=find(tnames,r"(?:notif(?:ication)?_text|work_note|description)")
    start=find(cnames,r"window_start",False)
    end=find(cnames,r"window_end",False)
    if bool(start)!=bool(end):
        raise ValueError("Incomplete prediction window")
    ids=set()
    windows=set()
    for r in read(test,[asset]+([start,end] if start else [])):
        key=identifier(r[asset])
        if key in ids:
            raise ValueError("Repeated candidate. Check for multiple forecast windows.")
        ids.add(key)
        if start:
            windows.add((day(r[start]),day(r[end])))
    if len(ids)!=329 or len(windows)>1:
        raise ValueError("Expected 329 distinct candidates in one prediction window")
    cutoff=CUTOFF
    if windows:
        a,b=next(iter(windows))
        if a>b:
            raise ValueError("Reversed forecast dates")
        cutoff=min(CUTOFF,a-timedelta(days=1))
    types,mentions=Counter(),Counter()
    events=defaultdict(dict)
    excluded=missing=0
    for r in read(train,[asset,when,category,note]):
        d=day(r[when])
        if d>cutoff:
            excluded+=1
            continue
        key=identifier(r[asset])
        label=kind(r[category])
        text=str(r[note] or "").strip()
        missing+=int(not text)
        flags=[k for k,v in mention_status(text).items() if v=="mention"]
        mentions.update(flags)
        types[label]+=1
        weight={"breakdown":1.,"corrective":.55,"preventive":.05,"unclassified":.12}[label]
        weight+=min(.20,.05*len(flags))
        events[key][d]=max(events[key].get(d,0),weight)
    if not ids.intersection(events):
        raise ValueError("No eligible training events match the prediction IDs. Check the dictionary.")
    loads={}
    fleet={}
    for path in group("reference"):
        names=pq.read_schema(path).names
        peak=find(names,r"peak_(?:load_)?kva(?:_avg_\d+_slots)?",False)
        rating=find(names,r"(?:.*_)?(?:capacity|rated|rating)_kva",False)
        observed=find(names,r"analysis_date|observed_on|reading_date",False)
        if not (peak and rating and observed):
            continue
        load_id=find(names,r"(?:.*_)?loading_key",False)
        fields=[peak,rating,observed]+([asset] if asset in names else [])+([load_id] if load_id else [])
        for r in read(path,fields):
            if day(r[observed])>cutoff or r[peak] is None or r[rating] is None:
                continue
            p,k=float(r[peak]),float(r[rating])
            if not isfinite(p) or not isfinite(k) or p<0 or k<=0 or not isfinite(p/k):
                raise ValueError("Invalid loading or capacity")
            if load_id and r[load_id] is not None:
                lid=identifier(r[load_id])
                fleet[lid]=max(fleet.get(lid,0),p/k)
            if asset in names and r[asset] is not None:
                key=identifier(r[asset])
                if key in ids:
                    loads[key]=max(loads.get(key,0),p/k)
    ranked,status=score(ids,events,loads,cutoff)
    return dict(data_mode="private",history_mode=True,model_status=status,cutoff=cutoff.isoformat(),
                replay=replay(events,cutoff,score),
                ranking=ranked,excluded_future=excluded,linked_loads=len(loads),
                fleet_loading_keys=len(fleet),fleet_above=sum(x>1 for x in fleet.values()),
                evaluation={"status":"unavailable_without_verified_outcomes"},
                fleet_notes=dict(notifications=sum(types.values()),event_counts=dict(types),
                                 keyword_mentions=dict(mentions),missing_notes=missing))


def save(payload,dest,template):
    page=dest/"Inspection planner.html"
    for path,body in [(dest/"report.json",json.dumps(payload,allow_nan=False)),(page,template(payload))]:
        with path.open("x",encoding="utf-8") as f:
            path.chmod(0o600)
            f.write(body)
    return page
