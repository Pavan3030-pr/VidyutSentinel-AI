"""Private history-first ranking. Never infer masked identities from display names."""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from math import isfinite
from decimal import Decimal
from pathlib import Path
import json
import csv
import re

import pyarrow.parquet as pq
from sklearn.ensemble import IsolationForest

from .baselines import rank_scores
from .notes import mention_status
from .rank_local import CUTOFF
from .replay import replay, selection_policy
from .locked import seal

def day(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return datetime.fromisoformat(str(value).strip().replace("Z","+00:00")).date()


def identifier(value, bits=64):
    """Normalize lossless numeric IDs. Never coerce digit strings or missing IDs."""
    if isinstance(value, bytes):
        try:
            value=value.decode("utf-8")
        except UnicodeDecodeError:
            return None
    if isinstance(value, str):
        key=value.strip()
        return key if key and key.isprintable() else None
    if type(value) is int:
        return str(value)
    if isinstance(value, Decimal) and value.is_finite() and value==value.to_integral_value():
        return str(int(value))
    if isinstance(value,float) and isfinite(value) and value.is_integer():
        precision={16:11,32:24,64:53}.get(bits,0)
        if precision and abs(value)<2**precision:
            return str(int(value))
    return None


def key_reader(path, field):
    dtype=pq.read_schema(path).field(field).type
    bits={"halffloat":16,"float":32,"double":64}.get(str(dtype),64)
    return lambda row: identifier(row[field],bits)


def optional_day(value):
    try:
        return day(value)
    except (ValueError,TypeError,OverflowError):
        return None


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


def score(ids,events,loads,cutoff,half_life=90,load_weight=.35,anomaly_weight=.10):
    # One feature record per candidate. Repeated notifications on a day
    # are retained in the audit but only the strongest counts toward burden.
    result=[]
    features=[]
    for key in sorted(ids):
        days={d:w for d,w in events.get(key,{}).items() if d<=cutoff}
        load=loads.get(key)
        age=min(((cutoff-d).days for d in days),default=None)
        burden=sum(w*2**(-((cutoff-d).days/half_life)) for d,w in sorted(days.items()))
        pressure=burden/(1+burden)
        if load is None and age is None:
            base=None
        else:
            base=100*pressure if load is None else 100*((1-load_weight)*pressure+load_weight*load/(1+load))
        row=dict(asset_id=key,history_days=len(days),last_days=age,loading_score=load,
                 engineering_score=base,anomaly_bonus=None if base is None else 0.,
                 hybrid_score=base,evidence_status="unknown" if base is None else "observed",
                 reason_codes=[],recommended_review="data_collection" if base is None else "engineer_triage")
        row["weighted_activity"]=burden
        row["frequency_score"]=len(days) if days else None
        row["feature_contributions"]={"history_pressure":100*pressure if load is None else 100*(1-load_weight)*pressure,"loading_pressure":0. if load is None else 100*load_weight*load/(1+load)} if base is not None else None
        row["activity_30d"]=sum(0<=(cutoff-d).days<=30 for d in days)
        row["activity_90d"]=sum(0<=(cutoff-d).days<=90 for d in days)
        row["mean_event_weight"]=sum(days.values())/len(days) if days else None
        if age is not None:
            features.append((row,[len(days),age,burden,row["activity_30d"],row["activity_90d"],row["mean_event_weight"]]))
        row["recent_activity"]=[dict(date=d.isoformat(),weight=round(days[d],3))
                                for d in sorted(days,reverse=True)[:3]]
        result.append(row)
    status="insufficient_reference"
    if len(features)>=20 and len({tuple(x) for _,x in features})>1:
        x=[v for _,v in features]
        model=IsolationForest(n_estimators=128,random_state=42,n_jobs=1).fit(x)
        raw=-model.score_samples(x)
        for (row,v),val in zip(features,raw):
            # Low activity alone cannot earn a bonus.
            pct=float((raw<val).mean())
            bonus=anomaly_weight*(100-row["engineering_score"])*pct*min(1.,v[2]/2)
            row["anomaly_bonus"]=bonus
            row["hybrid_score"]+=bonus
        status="fitted_snapshot"
    return rank_scores(result,"hybrid_score"),status


def verified_crosswalk(path, ids):
    """Explicit utility-confirmed one-to-one mapping; reject ambiguity."""
    mapping={}
    used=set()
    with path.open(encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            key=identifier(row["dt_maint_id"])
            load=identifier(row["dt_loading_key"])
            if row["link_verified"].strip().lower()!="true" or key not in ids or not load:
                raise ValueError("Unverified or invalid crosswalk entry")
            if load in mapping or key in used:
                raise ValueError("Ambiguous crosswalk")
            mapping[load]=key
            used.add(key)
    return mapping


def prepare(paths, crosswalk=None):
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
    candidate_key=key_reader(test,asset)
    history_key=key_reader(train,asset)
    issues=Counter()
    ids=set()
    windows=set()
    for r in read(test,[asset]+([start,end] if start else [])):
        key=candidate_key(r)
        if key is None:
            raise ValueError("Candidate ID missing or unsafe to convert. Check the original candidate export locally. No candidates removed.")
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
    alternate_dates=[n for n in ("malfunct_start","malfunct_end") if n in tnames]
    types,mentions=Counter(),Counter()
    events=defaultdict(dict)
    excluded=missing=0
    diagnostics=Counter()
    seen_candidate_ids=set()
    candidate_missing_date_ids=set()
    candidate_future_ids=set()
    for r in read(train,[asset,when,category,note]+alternate_dates):
        diagnostics["training_rows"]+=1
        d=optional_day(r[when])
        key=history_key(r)
        if d is None:
            diagnostics["missing_dates" if r[when] is None else "unparseable_dates"]+=1
        if key is None:
            diagnostics["invalid_ids_all_rows"]+=1
        elif key in ids:
            seen_candidate_ids.add(key)
            diagnostics["candidate_rows_before_date_filter"]+=1
            if d is None:
                diagnostics["candidate_rows_invalid_date"]+=1
                candidate_missing_date_ids.add(key)
        if d is None:
            # Alternate timestamps are diagnostic, not proof of notification availability.
            for field in alternate_dates:
                alt=optional_day(r[field])
                if alt is not None:
                    diagnostics[field+"_available"]+=1
                    if alt<=cutoff and key in ids:
                        diagnostics[field+"_candidate_before_cutoff"]+=1
            diagnostics["history_disposition_missing_or_invalid_date"]+=1
            issues["history_date"]+=1
            continue
        if d>cutoff:
            if key in ids:
                candidate_future_ids.add(key)
            diagnostics["history_disposition_future"]+=1
            excluded+=1
            continue
        if key is None:
            diagnostics["history_disposition_invalid_id"]+=1
            issues["history_id"]+=1
            continue
        diagnostics["history_disposition_accepted_candidate" if key in ids else "history_disposition_accepted_non_candidate"]+=1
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
    mapping=verified_crosswalk(crosswalk,ids) if crosswalk is not None else {}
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
        fleet_key=key_reader(path,load_id) if load_id else None
        linked_key=key_reader(path,asset) if asset in names else None
        for r in read(path,fields):
            diagnostics["loading_rows"]+=1
            reading_day=optional_day(r[observed])
            if reading_day is None:
                diagnostics["loading_disposition_invalid_date"]+=1
                issues["reading_date"]+=1
                continue
            if reading_day>cutoff:
                diagnostics["loading_disposition_future"]+=1
                continue
            try:
                p,k=float(r[peak]),float(r[rating])
                if not isfinite(p) or not isfinite(k) or p<0 or k<=0 or not isfinite(p/k):
                    raise ValueError()
            except (TypeError,ValueError,OverflowError):
                diagnostics["loading_disposition_invalid_value"]+=1
                issues["reading_value"]+=1
                continue
            diagnostics["loading_disposition_valid_measurement"]+=1
            if fleet_key:
                lid=fleet_key(r)
                if lid is None:
                    issues["fleet_id"]+=1
                else:
                    fleet[lid]=max(fleet.get(lid,0),p/k)
                    if lid in mapping:
                        key=mapping[lid]
                        loads[key]=max(loads.get(key,0),p/k)
            if linked_key:
                key=linked_key(r)
                if key is None:
                    issues["reading_id"]+=1
                elif key in ids:
                    loads[key]=max(loads.get(key,0),p/k)
    for prefix,total in [("history_disposition_", "training_rows"),("loading_disposition_", "loading_rows")]:
        accounted=sum(v for k,v in diagnostics.items() if k.startswith(prefix))
        if accounted!=diagnostics[total]:
            raise ValueError("Input row reconciliation failed: "+prefix)
        diagnostics[prefix+"reconciled"]=accounted
    diagnostics["crosswalk_entries"]=len(mapping)
    diagnostics["crosswalk_entries_without_eligible_reading"]=len(set(mapping.values())-loads.keys())
    ranked,status=score(ids,events,loads,cutoff)
    if len(ranked)!=len(ids) or {r["asset_id"] for r in ranked}!=ids:
        raise ValueError("Candidate reconciliation failed")
    for row in ranked:
        key=row["asset_id"]
        if row["hybrid_score"] is None:
            row["reason_codes"]=[
                code for condition,code in [
                    (key not in seen_candidate_ids,"NO_MATCHING_HISTORY"),
                    (key in candidate_missing_date_ids,"MISSING_NOTIFICATION_DATE"),
                    (key in candidate_future_ids,"POST_CUTOFF_HISTORY"),
                    (key not in loads,"NO_LINKED_LOADING")
                ] if condition
            ]
    diagnostics["candidates_without_matching_history"]=len(ids-seen_candidate_ids)
    diagnostics["candidates_missing_date_without_eligible_history"]=len(candidate_missing_date_ids-events.keys())
    diagnostics["candidates_future_without_eligible_history"]=len(candidate_future_ids-events.keys())
    # Compare the fitted hybrid against the transparent engineering ordering.
    stability=[]
    baseline=rank_scores(ranked,"engineering_score")
    for k in (5,10,20,50):
        left={r["asset_id"] for r in ranked[:k] if r["hybrid_score"] is not None}
        right={r["asset_id"] for r in baseline[:k] if r["engineering_score"] is not None}
        stability.append(dict(k=k,hybrid_count=len(left),baseline_count=len(right),
                              overlap=len(left&right),jaccard=len(left&right)/len(left|right) if left|right else None))
    for row in ranked:
        history=row["history_days"]>0
        loading=row["loading_score"] is not None
        row["evidence_sources"]=int(history)+int(loading)
        row["evidence_confidence"]="dual_source" if history and loading else "single_source" if history or loading else "unavailable"
    sensitivity=[]
    for label,half,load_weight,anomaly_weight in [
        ("Short memory",45,.35,.10),("Long memory",180,.35,.10),
        ("Lower load weight",90,.15,.10),("Higher load weight",90,.55,.10),
        ("No anomaly bonus",90,.35,0.)]:
        alternative,_=score(ids,events,loads,cutoff,half,load_weight,anomaly_weight)
        comparisons=[]
        for k in (5,10,20,50):
            left={r["asset_id"] for r in ranked[:k] if r["hybrid_score"] is not None}
            right={r["asset_id"] for r in alternative[:k] if r["hybrid_score"] is not None}
            comparisons.append(dict(k=k,overlap=len(left&right),jaccard=len(left&right)/len(left|right) if left|right else None))
        sensitivity.append(dict(label=label,half_life=half,load_weight=load_weight,anomaly_weight=anomaly_weight,comparisons=comparisons))
    folds=replay(events,cutoff,score)
    payload=dict(model_selection=selection_policy(folds),sensitivity=sensitivity,stability=stability,forecast_window=[a.isoformat(),b.isoformat()] if windows else None,
                data_mode="private",history_mode=True,input_issues=dict(issues),model_status=status,cutoff=cutoff.isoformat(),
                replay=folds,
                coverage_diagnostics=dict(diagnostics, candidates_total=len(ids), candidates_with_history=len(ids.intersection(events)), candidates_with_linked_load=len(loads), candidates_scored=sum(r["hybrid_score"] is not None for r in ranked)),
                ranking=ranked,excluded_future=excluded,linked_loads=len(loads),
                fleet_loading_keys=len(fleet),fleet_above=sum(x>1 for x in fleet.values()),
                evaluation={"status":"unavailable_without_verified_outcomes"},
                fleet_notes=dict(notifications=sum(types.values()),event_counts=dict(types),
                                 keyword_mentions=dict(mentions),missing_notes=missing))
    payload["ranking_digest"]=seal(payload)
    return payload


def save(payload,dest,template):
    page=dest/"Inspection planner.html"
    for path,body in [(dest/"report.json",json.dumps(payload,allow_nan=False)),(page,template(payload))]:
        with path.open("x",encoding="utf-8") as f:
            path.chmod(0o600)
            f.write(body)
    return page
