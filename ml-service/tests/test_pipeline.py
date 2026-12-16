import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from datetime import date
from app.pipeline import run_pipeline

class PipelineTest(unittest.TestCase):
    def test_end_to_end(self):
        with TemporaryDirectory() as d:
            a,b = Path(d)/"master.csv",Path(d)/"loading.csv"
            a.write_text("asset_id,rated_kva\nA,100\nB,50\n")
            b.write_text("asset_id,observed_on,peak_kva\nA,2026-05-01,120\n")
            result = run_pipeline(a,b,date(2026,5,31))
            self.assertEqual(result["audit"]["coverage"],.5)
            self.assertEqual(len(result["features"]),2)
            self.assertIsNone(result["features"][1]["loading_ratio"])
            self.assertEqual(result["cutoff"],"2026-05-31")
