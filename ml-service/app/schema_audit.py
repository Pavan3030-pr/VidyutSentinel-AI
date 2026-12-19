"""Read-only local schema audit; never emit row values or identifiers."""
import json
from pathlib import Path
from itertools import combinations
from collections import Counter
import re
import pyarrow.parquet as pq
from .history import key_reader, read, optional_day

def audit(root):
    root=Path(root).resolve()
    if not root.is_dir():
        raise ValueError("Dataset directory does not exist")
    inventory=[]
    other_files=Counter()
    keys={}
    for path in root.rglob("*"):
        if path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(root) and path.suffix.lower()!=".parquet":
            other_files[path.suffix.lower() or "(none)"]+=1
    for i,path in enumerate(sorted(Path(root).rglob("*.parquet"))):
        if path.is_symlink() or not path.resolve().is_relative_to(Path(root).resolve()):
            continue
        label=f"file_{i+1}"
        schema=pq.read_schema(path)
        entry={"file":label,"partition":path.parent.name,"rows":pq.ParquetFile(path).metadata.num_rows,"fields":[]}
        for field in schema:
            name=field.name
            item={"name":name,"type":str(field.type)}
            if re.search(r"(?:_id|_key)$",name,re.I) and path.parent.name in {"train","test","reference"}:
                normalize=key_reader(path,name)
                values=set()
                invalid=0
                for row in read(path,[name]):
                    value=normalize(row)
                    if value is None:
                        invalid+=1
                    else:
                        values.add(value)
                item.update(distinct=len(values),invalid=invalid,duplicate_occurrences=entry["rows"]-invalid-len(values))
                keys[(label,name)]=values
            elif re.search(r"date$|^observed_on$|^malfunct_(start|end)$",name,re.I) and path.parent.name in {"train","reference"}:
                missing=invalid=0
                for row in read(path,[name]):
                    if row[name] is None:
                        missing+=1
                    elif optional_day(row[name]) is None:
                        invalid+=1
                item.update(missing=missing,unparseable=invalid)
            entry["fields"].append(item)
        inventory.append(entry)
    overlaps=[]
    for (a,x),(b,y) in combinations(keys,2):
        if a==b:
            continue
        n=len(keys[a,x]&keys[b,y])
        if n:
            overlaps.append({"left":[a,x],"right":[b,y],"shared_distinct":n,"left_distinct":len(keys[a,x]),"right_distinct":len(keys[b,y])})
    return {"non_parquet_inventory":dict(other_files),"parquet_count":len(inventory),"total_file_count":len(inventory)+sum(other_files.values()),"inventory":inventory,"overlaps":overlaps,"notice":"Overlap is diagnostic only; verify namespaces in the data dictionary before joining. No validation labels read."}

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    args=parser.parse_args()
    print(json.dumps(audit(args.folder),indent=2))
