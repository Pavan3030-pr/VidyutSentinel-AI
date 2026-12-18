import json
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import pyarrow as pa
import pyarrow.parquet as pq

from app.history import prepare
from app.desktop import run_folder


def example(root):
    def save(part,table):
        path=root/part/"fixture.parquet"
        path.parent.mkdir()
        pq.write_table(pa.table(table),path)
    ids=[f"unit-{n}" for n in range(329)]
    save("test",dict(asset_id=ids,window_start=["2026-05-01"]*329,window_end=["2026-05-31"]*329))
    save("train",dict(asset_id=ids[:300]+[ids[0],ids[0],ids[301]],
                      observed_on=[date(2026,4,1+i%28) for i in range(300)]+
                                  [date(2026,4,1),date(2026,4,2),date(2026,5,1)],
                      event_type=["corrective"]*300+["corrective","breakdown","breakdown"],
                      work_note=["hidden fixture note"]*300+["hidden fixture note","Oil leak","Overheat"]))
    save("reference",dict(loading_key=[ids[301],ids[301]],peak_kva=[101.,120.],
                          rated_kva=[100.,100.],observed_on=["2026-04-01"]*2))
    (root/"val").mkdir()
    (root/"val"/"unreadable.parquet").write_bytes(b"not a valid partition")
    return list(root.rglob("*.parquet"))


class HistoryTests(TestCase):
    def test_repeated_notifications_and_unlinked_load(self):
        with TemporaryDirectory() as tmp:
            payload=prepare(example(Path(tmp)))
        rows={a["asset_id"]:a for a in payload["ranking"]}
        self.assertEqual(len(rows),329)
        self.assertEqual(rows["unit-0"]["history_days"],2)
        self.assertIsNone(rows["unit-301"]["hybrid_score"])
        self.assertEqual(payload["excluded_future"],1)
        self.assertEqual(payload["fleet_above"],1)
        self.assertEqual(payload["linked_loads"],0)
        self.assertEqual(payload["model_status"],"fitted_snapshot")
        self.assertNotIn("hidden fixture note",json.dumps(payload))

    def test_no_prompts_or_raw_notes(self):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)/"statement_4"
            folder.mkdir()
            example(folder)
            with patch("app.desktop.subprocess.run") as launch, patch("builtins.print"):
                run_folder(folder,lambda *_:self.fail("Unexpected prompt"),True)
            html=Path(launch.call_args.args[0][1]).read_text()
            self.assertIn('"history_mode": true',html)
            self.assertNotIn("hidden fixture note",html)

    def test_reject_future_only(self):
        with TemporaryDirectory() as tmp:
            paths=example(Path(tmp))
            train=next(p for p in paths if p.parent.name=="train")
            pq.write_table(pa.table(dict(asset_id=["unit-0"],observed_on=["2026-05-01"],
                                         event_type=["breakdown"],work_note=["Oil leak"])),train)
            with self.assertRaises(ValueError):
                prepare(paths)

    def test_lossless_keys(self):
        from app.history import identifier
        from decimal import Decimal
        for x in (7,7.,Decimal("7.0"),b"7"," 7 "):
            self.assertEqual(identifier(x),"7")
        self.assertEqual(identifier("007"),"007")
        for x in (None,True," ",b"\xff",float("nan"),float("inf"),2.5,float(2**53)):
            self.assertIsNone(identifier(x))
        self.assertIsNone(identifier(float(2**24),32))

    def test_nullable_history_and_loading(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            paths=example(root)
            def replace(part,values):
                path=root/part/"fixture.parquet"
                tab=pq.read_table(path)
                pq.write_table(tab.set_column(0,tab.column_names[0],pa.array(values)),path)
            replace("test",[float(i) for i in range(329)])
            replace("train",[None,1.0,2.5]+[float(i) for i in range(3,303)])
            replace("reference",[" ","other"])
            payload=prepare(paths)
            rows={r["asset_id"]:r for r in payload["ranking"]}
            self.assertEqual(len(rows),329)
            self.assertEqual(rows["1"]["history_days"],1)
            self.assertIsNone(rows["0"]["hybrid_score"])
            self.assertEqual(payload["input_issues"],{"history_id":2,"fleet_id":1})
            self.assertEqual(payload["fleet_loading_keys"],1)
            replace("test",[None]+list(range(1,329)))
            with self.assertRaisesRegex(ValueError,"Candidate ID"):
                prepare(paths)
            replace("test",[0.,0.]+[float(i) for i in range(2,329)])
            with self.assertRaisesRegex(ValueError,"Repeated candidate"):
                prepare(paths)
