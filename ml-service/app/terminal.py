"""Local-only, interactive alternative to the Mac file picker."""
import os
from pathlib import Path
from .desktop import run_folder

ALIASES = {
    "Transformer register — choose the correct file from the data dictionary": {"dt_master.parquet","master.parquet"},
    "Matching transformer ID": {"asset_id","dt_id","transformer_id","dtr_id","dt_code"},
    "Rated capacity": {"rated_kva","capacity_kva","rating_kva","dt_capacity_kva"},
    "Peak apparent load": {"peak_kva","peak_load_kva","peak_loading_kva","max_kva"},
    "Observation date": {"observed_on","reading_date","observation_date"},
    "Unique event ID": {"notification_id"},
    "Maintenance text": {"work_note"},
    "Event type (preventive, corrective or breakdown)": {"event_type"},
}


def pick(prompt, options):
    if not options:
        raise ValueError("No matching fields")
    if len(options)==1 and not options[0].startswith("["):
        return options[0]
    names=ALIASES.get(prompt,ALIASES.get(prompt.split(" — ")[-1],set()))
    matches=[s for s in options if Path(s).name.lower().replace(" ","_") in names]
    if len(matches)==1:
        return matches[0]
    print(prompt)
    for i,option in enumerate(options,1):
        print(i,ascii(option))
    while True:
        choice=input("Type the number, or q to cancel: ").strip()
        if choice.lower()=="q":
            raise SystemExit("Cancelled")
        if choice.isdecimal() and 1<=int(choice)<=len(options):
            return options[int(choice)-1]


def assess_saved(root):
    from .locked import assess
    from .desktop import standalone
    from .history import save
    from tempfile import mkdtemp
    import subprocess
    reports=sorted(p for p in root.glob("Problem-4-*/Review-*/report.json")
                   if p.is_file() and p.resolve().is_relative_to(root.resolve()) and not p.is_symlink())
    if not reports:
        raise ValueError("Generate a private history report first.")
    report=Path(pick("Choose the original saved ranking",[str(p) for p in reports]))
    labels=report.parent/"verified-outcomes.csv"
    if not labels.is_file() or labels.is_symlink():
        raise ValueError("Expected verified-outcomes.csv beside the selected report. Never substitute notification logs.")
    payload=assess(report,labels)
    dest=Path(mkdtemp(prefix="Evaluation-",dir=report.parent.parent))
    page=save(payload,dest,standalone)
    print("Saved private evaluation in",page)
    subprocess.run(["/usr/bin/open",str(page)],check=True)


def main():
    os.umask(0o077)
    root=Path.home()/"Odisha-Private"
    if os.environ.get("VIDYUT_EVALUATE")=="1":
        return assess_saved(root)
    folders=sorted(p for p in root.glob("Problem-4-*/statement_4")
                   if p.is_dir() and p.resolve().is_relative_to(root.resolve()))
    if not folders:
        raise SystemExit("No extracted Problem 4 folder found under ~/Odisha-Private.")
    folder=Path(pick("Select the download to use",[str(p) for p in folders]))
    print("Found statement_4. Keep all mapping choices and output private.")
    run_folder(folder,pick,terminal=True)


if __name__=="__main__":
    try:
        main()
    except (EOFError,KeyboardInterrupt):
        raise SystemExit("Cancelled")
    except Exception as exc:
        print("Local validation stopped. Review the following message privately.")
        print(ascii(str(exc)))
        raise SystemExit(2)
