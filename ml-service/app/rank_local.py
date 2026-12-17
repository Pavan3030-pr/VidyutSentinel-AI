"""Offline canonical-input runner. Output stays outside repository, no row logging."""
import argparse,json,os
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

def run_local(master,loading,candidates,output,expected_count=329):
    master,loading,candidates,output=map(outside_repository,(master,loading,candidates,output))
    data=run_pipeline(master,loading,CUTOFF)
    ids=[row["asset_id"].strip() for row in read_rows(candidates,("asset_id",))]
    ranking=rank_snapshot(data["features"],ids,expected_count)
    payload=json.dumps({"cutoff":data["cutoff"],"audit":data["audit"],"ranking":ranking},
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
    args=p.parse_args()
    try:
        run_local(args.master,args.loading,args.candidates,args.output,args.expected_count)
    except (ValueError,OSError,KeyError):
        p.exit(2,"Ranking failed: check local paths, schema, units, cutoff and unique candidate IDs. No output was uploaded.\n")
    print("Local ranking saved. Review it privately; never commit real outputs.")

if __name__=="__main__":
    main()
