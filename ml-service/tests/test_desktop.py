import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

from app.desktop import build, standalone
from app.sources import prepared


def fixture(root):
    files={}
    ids=[f"{n:05}" for n in range(1151)]
    for role, columns in {
        "master":{"asset_id":ids,"rated_kva":[50]*1151},
        "loading":{"asset_id":ids,"peak_kva":[None if i%11==0 else 30+i%119 for i in range(1151)]},
        "candidates":{"asset_id":ids[:329]},
    }.items():
        files[role]=root/(role+".parquet")
        pq.write_table(pa.table(columns),files[role])
    return files


class DesktopTests(unittest.TestCase):
    def test_private_report_full_scale(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            page=build(fixture(root),{"loading":{"unit":"percent","snapshot_month":"2026-05"}},root)
            report=json.loads((root/"report.json").read_text())
            self.assertEqual(report["ranking"]["candidate_count"],329)
            self.assertEqual(report["ranking"]["unknown_candidates"],30)
            self.assertAlmostEqual(report["audit"]["loading_ratio"]["max"],1.48)
            self.assertIsNone(report["quality"]["older_than_30_days"])
            self.assertEqual(report["stability"]["trials"],8)
            self.assertEqual(page.stat().st_mode & 0o077,0)
            html=page.read_text()
            self.assertIn("default-src 'none'",html)
            self.assertNotIn('src="desk.js"',html)
            self.assertNotIn('href="desk.css"',html)

    def test_embedded_ids_cannot_end_script(self):
        payload={"id":"</script><img src=x>"}
        html=standalone(payload)
        self.assertNotIn(payload["id"],html)
        self.assertEqual(json.loads(html.split('type="application/json">')[1].split('</script>')[0]),payload)

    def test_date_mapping_cannot_be_overridden(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            cfg=root/"map.json"
            cfg.write_text(json.dumps({"loading":{"snapshot_month":"2026-05",
                                                  "columns":{"observed_on":"day"}}}))
            with self.assertRaises(ValueError):
                with prepared(fixture(root),cfg,root):
                    self.fail("Ambiguous date policy accepted")

