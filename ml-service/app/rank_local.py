"""Offline canonical-input runner. Output stays outside repository, no row logging."""
import argparse,json,os,csv,zipfile
from .sources import prepared
from .evidence import provenance, quality, stability
from .notes import analyze_notes
from .validation import evaluate, sensitivity
from datetime import date
from pathlib import Path
from .ingestion import read_rows
from .pipeline import run_pipeline
from .ranking import rank_snapshot

REPO=Path(__file__).resolve().parents[2]
CUTOFF=date(2026,5,31)

def outside_repository(path):
    path=Path(path).expanduser().resolve()
    if path.is_relative_to(REPO):
        raise ValueError("Keep local utility inputs and outputs outside the repository")
    return path

def run_local(master,loading,candidates,output,expected_count=329, notes=None, outcomes=None, expected_assets=None, mapping=None):
    output = outside_repository(output)
    paths = dict(master=master, loading=loading, candidates=candidates, notes=notes, outcomes=outcomes)
    paths = {k:outside_repository(v) for k,v in paths.items() if v is not None}
    with prepared(paths, outside_repository(mapping) if mapping else None, output.parent) as inputs:
        return _run(**inputs,output=output,expected_count=expected_count,expected_assets=expected_assets,
                    mapping_path=outside_repository(mapping) if mapping else None)


def _run(master, loading, candidates, output, expected_count, expected_assets, notes=None, outcomes=None, mapping_path=None):
    data=run_pipeline(master,loading,CUTOFF)
    ids=[row["asset_id"].strip() for row in read_rows(candidates,("asset_id",))]
    if not ids or not data["features"]:
        raise ValueError("Empty cohort")
    if expected_assets is not None and len(data["features"]) != expected_assets:
        raise ValueError("Unexpected master size")
    ranking=rank_snapshot(data["features"],ids,expected_count)
    sources = dict(master=master,loading=loading,candidates=candidates,notes=notes,outcomes=outcomes)
    report = {"provenance":provenance({k:v for k,v in sources.items() if v is not None}),
              "quality":quality(loading,data["features"],ids,CUTOFF),
              "stability":stability(data["features"],ids,ranking),
              "cutoff":data["cutoff"], "audit":data["audit"], "ranking":ranking,
              "sensitivity":sensitivity(ranking),
              "evaluation":evaluate(ranking, outside_repository(outcomes) if outcomes else None, CUTOFF),
              "fleet_notes":analyze_notes(outside_repository(notes), CUTOFF) if notes else None}
    if mapping_path:
        mapping_spec=json.loads(mapping_path.read_text(encoding="utf-8"))
        report["provenance"]["mapping"]=mapping_spec
        if "snapshot_month" in mapping_spec.get("loading",{}):
            report["quality"]["monthly"]=True
            report["quality"]["older_than_30_days"]=None
    payload=json.dumps(report,
                       allow_nan=False,indent=2)
    # Refuse overwrite, and restrict permissions on POSIX. No data is sent anywhere.
    with os.fdopen(os.open(output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"w",encoding="utf-8") as f:
        f.write(payload)
    return {"candidate_count":ranking["candidate_count"],"model_status":ranking["model_status"]}

def main():
    p=argparse.ArgumentParser(description="Run local transformer ranking on canonical inputs.")
    for field in ("master","loading","candidates","output"):
        p.add_argument("--"+field,required=True)
    p.add_argument("--expected-count",type=int,default=329)
    p.add_argument("--mapping")
    p.add_argument("--notes")
    p.add_argument("--outcomes")
    p.add_argument("--expected-assets",type=int,default=1151)
    args=p.parse_args()
    try:
        run_local(**vars(args))
    except (ValueError,OSError,KeyError,csv.Error,TypeError,zipfile.BadZipFile,OverflowError):
        p.exit(2,"Ranking failed: check local paths, schema, units, cutoff and unique candidate IDs. No output was uploaded.\n")
    print("Local ranking saved. Review it privately; never commit real outputs.")

if __name__=="__main__":
    main()
