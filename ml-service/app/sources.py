"""Private, explicit file conversion. No identifier inference or network access."""
import csv
import json
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from .ingestion import number

FIELDS = {
    "master": ("asset_id", "rated_kva"),
    "loading": ("asset_id", "observed_on", "peak_kva"),
    "candidates": ("asset_id",),
    "notes": ("notification_id", "observed_on", "event_type", "work_note"),
    "outcomes": ("asset_id", "window_start", "window_end", "breakdown", "link_verified"),
}


def rows(path, sheet, requested):
    if path.suffix.lower() == ".parquet":
        if sheet:
            raise ValueError("Sheet requires XLSX")
        import pyarrow.parquet as pq
        with pq.ParquetFile(path) as source:
            names = source.schema_arrow.names
            if (len(names) != len(set(names)) or len(set(requested)) != len(requested)
                    or not set(requested).issubset(names)):
                raise ValueError("Missing or ambiguous Parquet columns")
            yield requested
            for batch in source.iter_batches(batch_size=4096, columns=requested):
                if batch.schema.names != requested:
                    raise ValueError("Unexpected projection")
                for row in zip(*(column.to_pylist() for column in batch.columns)):
                    if any(isinstance(v, (bytes, list, dict, tuple)) for v in row):
                        raise ValueError("Flat scalar fields required")
                    if all(v is None or v == "" for v in row):
                        raise ValueError("Empty Parquet record")
                    yield row
        return
    if path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook
        book = load_workbook(path, read_only=True, data_only=False, keep_links=False)
        try:
            if not sheet and len(book.sheetnames) != 1:
                raise ValueError("Choose one worksheet explicitly")
            for row in book[sheet or book.sheetnames[0]].iter_rows():
                if any(c.data_type in ("f", "e") for c in row):
                    raise ValueError("Export values only")
                yield [c.value for c in row]
        finally:
            book.close()
    else:
        if sheet:
            raise ValueError("Sheet requires XLSX")
        with path.open(encoding="utf-8-sig", newline="") as stream:
            yield from csv.reader(stream, strict=True)


def convert(name, path, dest, spec):
    fields = FIELDS[name]
    if not isinstance(spec, dict) or set(spec)-{"columns", "sheet", "unit"}:
        raise ValueError("Unknown mapping option")
    columns = spec.get("columns", {})
    if not isinstance(columns, dict) or set(columns)-set(fields):
        raise ValueError("Unknown target column")
    unit = spec.get("unit", "kVA")
    if unit not in ("kVA", "VA", "MVA") or ("unit" in spec and name not in ("master","loading")):
        raise ValueError("Explicit apparent power units required")
    source = rows(path, spec.get("sheet"), [columns.get(k,k) for k in fields])
    header = next(source, [])
    if any(not isinstance(h,str) or not h.strip() for h in header) or len(set(header)) != len(header):
        raise ValueError("Invalid headers")
    indices = [header.index(columns.get(k,k)) for k in fields]
    if len(set(indices)) != len(fields):
        raise ValueError("Ambiguous mapping")
    with dest.open("x",newline="",encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        for row in source:
            if all(v is None or v == "" for v in row):
                continue
            if len(row) != len(header):
                raise ValueError("Malformed row")
            values = []
            for k, pos in zip(fields,indices):
                value = row[pos]
                if isinstance(value,bool):
                    raise ValueError("Unexpected Boolean")
                if isinstance(value,datetime):
                    if value.time() != datetime.min.time() or k not in ("observed_on","window_start","window_end"):
                        raise ValueError("Date without time required")
                    value = value.date().isoformat()
                if k.endswith("_kva") and value not in (None,""):
                    value = number(value)*{"kVA":1,"VA":.001,"MVA":1000}[unit]
                values.append(value)
            writer.writerow(values)


@contextmanager
def prepared(paths, mapping, parent):
    config = json.loads(mapping.read_text(encoding="utf-8")) if mapping else {}
    if not isinstance(config,dict) or set(config)-set(paths):
        raise ValueError("Invalid input mapping")
    with TemporaryDirectory(dir=parent) as folder:
        result = {}
        for name,path in paths.items():
            dest = Path(folder)/(name+".csv")
            convert(name,path,dest,config.get(name,{}))
            result[name]=dest
        yield result
