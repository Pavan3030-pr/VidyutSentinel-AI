from datetime import date
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

from app.rank_local import run_local
from app.sources import convert


class ParquetTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.master = self.write("master", {"rating":[100,50],"key":["001","002"],
                                            "ignore":[[1],[2]]})
        self.candidates = self.write("ids", {"asset_id":["002","001"]})
        self.config = self.root/"mapping.json"
        self.config.write_text(json.dumps({"master":{"columns":{"asset_id":"key",
                                                        "rated_kva":"rating"}}}))
        self.output = self.root/"report.json"

    def write(self, name, data):
        path = self.root/(name+".parquet")
        pq.write_table(pa.table(data), path, row_group_size=1)
        return path

    def execute(self, day):
        loads = self.write("loads", {"asset_id":["001","002"],"observed_on":[day,day],
                                     "peak_kva":[120,None]})
        run_local(self.master,loads,self.candidates,self.output,2,mapping=self.config)

    def test_projected_columns_and_missing_load(self):
        self.execute(date(2026,5,30))
        report = json.loads(self.output.read_text())
        a,b = report["ranking"]["candidate_ranking"]
        self.assertEqual(a["asset_id"],"001")
        self.assertAlmostEqual(a["loading_score"],1.2)
        self.assertIsNone(b["hybrid_score"])
        self.assertEqual(report["quality"]["missing_candidates"],1)
        self.assertEqual(report["evaluation"]["status"],"unavailable_without_verified_outcomes")

    def test_future_day_blocked(self):
        with self.assertRaises(ValueError):
            self.execute(date(2026,6,1))
        self.assertFalse(self.output.exists())

    def test_no_implicit_header_guess(self):
        with self.assertRaises(ValueError):
            convert("master",self.master,self.output,{})

    def test_reject_nested_id(self):
        path=self.write("nested",{"asset_id":[["a","b"]]})
        with self.assertRaises(ValueError):
            convert("candidates",path,self.output,{})

    def test_no_excel_sheet_in_parquet(self):
        with self.assertRaises(ValueError):
            convert("candidates",self.candidates,self.output,{"sheet":"A"})
