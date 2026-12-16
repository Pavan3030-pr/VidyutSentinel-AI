import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from datetime import date
from app.ingestion import ingest

class IngestionTest(unittest.TestCase):
    def run_case(self, loading, master="asset_id,rated_kva\nA,100\nB,50\n"):
        with TemporaryDirectory() as d:
            a, b = Path(d)/"a.csv", Path(d)/"b.csv"
            a.write_text(master)
            b.write_text("asset_id,observed_on,peak_kva\n"+loading)
            return ingest(a,b,date(2026,5,31))
    def test_missing_and_unmatched(self):
        rows, audit = self.run_case("A,2026-05-01,80\nA,2026-05-02,90\nC,2026-05-01,10\n")
        self.assertEqual(rows[0]["peak_kva"],90)
        self.assertIsNone(rows[1]["peak_kva"])
        self.assertEqual(audit,{"assets":2,"matched_assets":1,"unmatched_observations":1})
    def test_future(self):
        with self.assertRaises(ValueError): self.run_case("A,2026-06-01,80\n")
    def test_duplicate(self):
        with self.assertRaises(ValueError): self.run_case("A,2026-05-01,80\nA,2026-05-01,80\n")
    def test_invalid_number(self):
        with self.assertRaises(ValueError): self.run_case("A,2026-05-01,nan\n")
    def test_duplicate_master(self):
        with self.assertRaises(ValueError): self.run_case("", "asset_id,rated_kva\nA,100\nA,50\n")
