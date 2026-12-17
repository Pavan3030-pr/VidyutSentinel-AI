"""Local, aggregate maintenance-note analysis; never links notes to master IDs."""
from collections import Counter
from datetime import date
import re
from .ingestion import read_rows

TYPES = ("preventive", "corrective", "breakdown")
# Conservative keyword matching. Counts are textual mentions, not verified faults.
LEXICON = {
    "overload": r"\boverload(?:ed|ing)?\b",
    "oil_leak": r"\b(?:oil\s+leak(?:age|ing)?|leaking\s+oil)\b",
    "overheating": r"\b(?:overheat(?:ed|ing)?|high\s+temperature)\b",
    "insulation": r"\b(?:insulation|winding)\b",
    "connection": r"\b(?:loose\s+connection|terminal|bushing)\b",
    "protection": r"\b(?:fuse|arrester|lightning)\b",
    "moisture": r"\b(?:moisture|water\s+ingress)\b",
}
NEGATION = re.compile(r"\b(?:no|not|without|denies|negative\s+for|absence\s+of)\b(?:\s+\w+){0,4}\s*$",re.I)

def mention_status(note):
    """Return category flags only. Ambiguous/negated text is not positive evidence."""
    result = {}
    for category, pattern in LEXICON.items():
        matches = list(re.finditer(pattern,note,re.I))
        if matches:
            uncertain = False
            for m in matches:
                prefix = note[max(0,m.start()-100):m.start()]
                suffix = note[m.end():m.end()+36]
                if NEGATION.search(prefix) or re.match(r"\s+(?:not|absent|ruled\s+out)\b",suffix,re.I):
                    uncertain = True
            result[category] = "uncertain" if uncertain else "mention"
    return result

def analyze_notes(path, cutoff, start=None):
    """Count events in a closed date interval; fail on future rows, skip earlier rows."""
    if start is not None and start > cutoff:
        raise ValueError("Invalid note interval")
    types, mentions, uncertain = Counter(),Counter(),Counter()
    by_type = {kind:Counter() for kind in TYPES}
    seen = set()
    missing = 0
    for row in read_rows(path,("notification_id","observed_on","event_type","work_note")):
        key=row["notification_id"].strip()
        event_date=date.fromisoformat(row["observed_on"])
        kind=row["event_type"].strip().lower()
        if not key or key in seen or kind not in TYPES or event_date > cutoff:
            raise ValueError("Invalid note record, duplicate notification, or future date")
        seen.add(key)
        if start is not None and event_date < start:
            continue
        types[kind]+=1
        note=row["work_note"].strip()
        if not note:
            missing+=1
        for category,status in mention_status(note).items():
            if status=="mention":
                mentions[category]+=1
                by_type[kind][category]+=1
            else:
                uncertain[category]+=1
    return {"interval":{"start":start.isoformat() if start else None,"end":cutoff.isoformat()},
            "notifications":sum(types.values()),"missing_notes":missing,
            "event_counts":{k:types[k] for k in TYPES},
            "keyword_mentions":dict(sorted(mentions.items())),
            "uncertain_mentions":dict(sorted(uncertain.items())),
            "mentions_by_type":{k:dict(sorted(v.items())) for k,v in by_type.items()},
            "scope":"fleet_aggregate_only","interpretation":"text_mentions_not_confirmed_faults"}
