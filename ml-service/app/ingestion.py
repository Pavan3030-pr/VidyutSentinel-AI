"""Local-only canonical CSV ingestion. No network or implicit joins."""
import csv
from pathlib import Path
from datetime import date
from math import isfinite

def read_rows(path, required):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        headers = reader.fieldnames or []
        if any(not h.strip() for h in headers) or len(headers) != len(set(headers)) or not set(required).issubset(headers):
            raise ValueError("Invalid schema")
        for row in reader:
            if None in row or any(row[k] is None for k in headers):
                raise ValueError("Malformed row")
            yield row

def number(value, positive=False):
    n = float(value)
    if not isfinite(n) or n < 0 or (positive and n == 0):
        raise ValueError("Invalid numeric value")
    return n

def ingest(master_path, loading_path, cutoff):
    assets = {}
    for row in read_rows(master_path, ("asset_id", "rated_kva")):
        key = row["asset_id"].strip()
        if not key or key in assets:
            raise ValueError("Missing or duplicate asset identifier")
        assets[key] = {"asset_id": key, "rated_kva": number(row["rated_kva"], True), "peak_kva": None}
    seen = set()
    unmatched = 0
    for row in read_rows(loading_path, ("asset_id", "observed_on", "peak_kva")):
        key = row["asset_id"].strip()
        observed = date.fromisoformat(row["observed_on"])
        if not key or observed > cutoff:
            raise ValueError("Invalid identifier or future observation")
        pair = (key, observed)
        if pair in seen:
            raise ValueError("Duplicate asset-date observation")
        seen.add(pair)
        peak = number(row["peak_kva"]) if row["peak_kva"].strip() else None
        if key not in assets:
            unmatched += 1
            continue
        if peak is None:
            continue
        previous = assets[key]["peak_kva"]
        assets[key]["peak_kva"] = peak if previous is None else max(previous, peak)
    return list(assets.values()), {"assets": len(assets), "matched_assets": sum(a["peak_kva"] is not None for a in assets.values()), "unmatched_observations": unmatched}
