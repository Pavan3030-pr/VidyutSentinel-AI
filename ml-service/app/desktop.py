"""Private macOS entry point. No web server, uploads or data in logs."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory, mkdtemp

from .rank_local import REPO, outside_repository, run_local
from .sources import FIELDS

STATIC = REPO/"backend/src/main/resources/static"


def standalone(payload):
    html = (STATIC/"planner.html").read_text(encoding="utf-8")
    html = html.replace('<a class="brand" href="./" aria-label="VidyutSentinel home">','<div class="brand">').replace('VidyutSentinel</a>','VidyutSentinel</div>')
    policy = "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"
    html = html.replace("<title>", f'<meta http-equiv="Content-Security-Policy" content="{policy}"><title>')
    html = html.replace('<link rel="stylesheet" href="desk.css">',
                        '<style>'+ (STATIC/"desk.css").read_text(encoding="utf-8")+'</style>')
    html = html.replace('<script src="desk.js"></script>',
                        '<script>'+ (STATIC/"desk.js").read_text(encoding="utf-8")+'</script>')
    html = html.replace('<script src="scenario.js"></script>',
                        '<script>'+ (STATIC/"scenario.js").read_text(encoding="utf-8")+'</script>')
    body = json.dumps(payload, allow_nan=False).replace("<", "\\u003c")
    return html.replace('type="application/json">null', 'type="application/json">'+body)


def build(files, config, destination):
    destination = outside_repository(destination)
    if destination.is_symlink() or destination.stat().st_mode & 0o077:
        raise PermissionError()
    report = destination/"report.json"
    with TemporaryDirectory(dir=destination) as work:
        mapping = Path(work)/"columns.json"
        mapping.write_text(json.dumps(config),encoding="utf-8")
        run_local(**files, output=report, mapping=mapping, expected_assets=1151)
    result = json.loads(report.read_text(encoding="utf-8"))
    if not result["audit"]["matched"] or result["ranking"]["unknown_candidates"] == 329:
        raise ValueError("No candidate readings matched")
    if "snapshot_month" in config.get("loading",{}):
        result["quality"]["monthly"]=True
    payload = {key:result[key] for key in ("quality","stability","cutoff")}
    payload.update(data_mode="private",fleet_notes=result.get("fleet_notes"), ranking=result["ranking"]["candidate_ranking"])
    page = destination/"Inspection planner.html"
    with os.fdopen(os.open(page,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"w",encoding="utf-8") as f:
        f.write(standalone(payload))
    return page


def ask(script,*args):
    proc = subprocess.run(["/usr/bin/osascript","-e","on run argv\n"+script+"\nend run",*args],
                          capture_output=True,text=True)
    if proc.returncode:
        if "-128" in proc.stderr:
            raise SystemExit()
        raise RuntimeError()
    return proc.stdout.rstrip("\n")


def choose(prompt, options):
    if not options:
        raise ValueError()
    answer = ask('set choices to items 2 thru -1 of argv\n'
                 'set picked to choose from list choices with title "VidyutSentinel" with prompt (item 1 of argv)\n'
                 'if picked is false then error number -128\nreturn item 1 of picked',prompt,*options)
    if answer not in options:
        raise ValueError()
    return answer


def wizard():
    import pyarrow.parquet as pq
    folder = outside_repository(ask('return POSIX path of (choose folder with prompt "Select the private folder containing reference and test folders")'))
    return run_folder(folder, choose)


def run_folder(folder, pick, terminal=False):
    import pyarrow.parquet as pq
    folder = outside_repository(folder)
    paths = [p for p in folder.rglob("*.parquet") if not p.is_symlink() and p.resolve().is_relative_to(folder)]
    from .history import prepare, save
    crosswalk = folder / 'verified-crosswalk.csv'
    if crosswalk.is_symlink():
        raise ValueError('Crosswalk must be a local regular file')
    payload = prepare(paths, crosswalk=crosswalk if crosswalk.is_file() else None)
    if payload is not None:
        out = Path(mkdtemp(prefix="Review-",dir=folder.parent))
        page = save(payload,out,standalone)
        if terminal:
            print("Private history report created. See the evidence notice before using the rankings.")
            print("Saved locally in",page)
        subprocess.run(["/usr/bin/open",str(page)],check=True)
        return
    config,files={},{}
    roles=[("master","Transformer register"),("loading","Peak load readings"),("candidates","Prediction candidates")]
    if any("train" in p.relative_to(folder).parts for p in paths):
        if pick("Include pre-cutoff fleet history? Use only a compatible training file, never held-out records.",
                  ["Include training notes","Continue without notes"])=="Include training notes":
            roles.append(("notes","Maintenance notifications"))
    for name,role in roles:
        preferred = {"notes":"train","candidates":"test"}.get(name,"reference")
        options = sorted(str(p.relative_to(folder)) for p in paths if p not in files.values()
                         and preferred in p.relative_to(folder).parts)
        if not options:
            raise ValueError()
        path = folder/pick(role+" — choose the correct file from the data dictionary",options)
        files[name]=path
        columns = pq.read_schema(path).names
        if not columns or len(columns)!=len(set(columns)) or any(len(c)>200 or not c.isprintable() for c in columns):
            raise ValueError()
        spec = {"columns":{}}
        labels={"notification_id":"Unique event ID","event_type":"Event type (preventive, corrective or breakdown)",
                "work_note":"Maintenance text","asset_id":"Matching transformer ID","rated_kva":"Rated capacity",
                "peak_kva":"Peak apparent load","observed_on":"Observation date"}
        for field in FIELDS[name]:
            available=[c for c in columns if c not in spec["columns"].values()]
            if field=="observed_on" and name=="loading":
                available.append("[Documented May 2026 snapshot without dates]")
            answer=pick(role+" — "+labels[field],available)
            if answer not in columns:
                spec["snapshot_month"]="2026-05"
            else:
                spec["columns"][field]=answer
        if name in ("master","loading"):
            spec["unit"]=pick(role+" — confirm apparent power units. Cancel for kW or unknown units.",["kVA","VA","MVA"] + (["percent","ratio"] if name=="loading" else []))
        config[name]=spec
    if terminal:
        for name,spec in config.items():
            print(name,ascii(spec))
        if input("Confirm these IDs, dates and units against the local dictionary. Run checks? [y/N] ").strip().lower() not in ("yes","y"):
            raise SystemExit("Cancelled")
        print("Checking coverage, ranking candidates and running stability tests…",flush=True)
    else:
        ask('display dialog "Confirm matching identifiers, reading dates and units against the local data dictionary. Reports stay in your private folder." buttons {"Cancel","Run checks"} default button 2 cancel button 1')
    out=Path(mkdtemp(prefix="Review-",dir=folder.parent))
    try:
        page=build(files,config,out)
    except Exception:
        if not any(out.iterdir()):
            out.rmdir()
        raise
    if terminal:
        print("Report saved locally in",page)
        if subprocess.run(["/usr/bin/open",str(page)]).returncode:
            print("Open the saved HTML page directly.")
    else:
        subprocess.run(["/usr/bin/open",str(page)],check=True)


if __name__ == "__main__":
    os.umask(0o077)
    try:
        wizard()
    except (ValueError,KeyError,TypeError,OverflowError):
        ask('display alert "Check your mapping" message "Select the dataset root. Verify unique asset IDs, one reading per asset and date, explicit kVA-compatible units, 1,151 assets and 329 candidate IDs. Check dates through 31 May 2026. No data was sent."')
        raise SystemExit(2)
    except Exception:
        ask('display alert "Could not finish" message "Check local folder permissions, available space and Parquet files. Keep reports private."')
        raise SystemExit(2)
