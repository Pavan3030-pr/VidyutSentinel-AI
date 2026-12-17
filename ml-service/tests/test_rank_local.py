import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from app.rank_local import run_local,outside_repository,REPO

class LocalRunnerTest(unittest.TestCase):
    def test_offline_run_and_no_overwrite(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            m,l,c,o=[root/name for name in ("master.csv","loading.csv","candidates.csv","result.json")]
            m.write_text("asset_id,rated_kva\nA,100\nB,50\n")
            l.write_text("asset_id,observed_on,peak_kva\nA,2026-05-15,120\n")
            c.write_text("asset_id\nA\nB\n")
            run_local(m,l,c,o,2)
            report=json.loads(o.read_text())
            self.assertEqual(report["cutoff"],"2026-05-31")
            self.assertEqual(report["ranking"]["candidate_count"],2)
            self.assertEqual(report["ranking"]["candidate_ranking"][0]["asset_id"],"A")
            with self.assertRaises(FileExistsError): run_local(m,l,c,o,2)
    def test_reject_repository_path(self):
        with self.assertRaises(ValueError): outside_repository(REPO/"data"/"example.csv")
