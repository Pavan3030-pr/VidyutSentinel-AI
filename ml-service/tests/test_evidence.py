from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from app.rank_local import CUTOFF
from app.evidence import provenance,quality,stability
from app.features import build_features
from app.ranking import rank_snapshot


class EvidenceTests(unittest.TestCase):
    def test_fingerprint(self):
        with TemporaryDirectory() as d:
            path=Path(d)/"private-name.csv"
            path.write_text("first")
            before=provenance({"loading":path})
            self.assertNotIn(str(path),str(before))
            path.write_text("second")
            self.assertNotEqual(before,provenance({"loading":path}))

    def test_age_uses_latest_nonempty_reading(self):
        with TemporaryDirectory() as d:
            path=Path(d)/"load"
            path.write_text("asset_id,observed_on,peak_kva\nA,2026-04-30,90\nA,2026-05-31,\nB,2026-05-01,0\nX,2026-05-31,5\n")
            report=quality(path,[dict(asset_id=k) for k in "ABC"],list("ABC"),CUTOFF)
            self.assertEqual(report,dict(missing_candidates=1,older_than_30_days=1,
                blank_matched_rows=1,unmatched_rows=1,review_required=True))

    def test_stability_refits_reproducibly(self):
        ids=[str(i) for i in range(25)]
        f=build_features([dict(asset_id=k,rated_kva=100,peak_kva=100+int(k)) for k in ids])
        snap=rank_snapshot(f)
        a=stability(f,ids,snap,trials=2)
        self.assertEqual(a,stability(f[::-1],ids,snap,trials=2))
        self.assertEqual(len(a["times_selected"]),20)
        self.assertTrue(all(0<=v<=2 for v in a["times_selected"].values()))

    def test_empty_reference_has_no_stability_claim(self):
        f=build_features([dict(asset_id="A",rated_kva=50,peak_kva=None)])
        r=stability(f,["A"],rank_snapshot(f))
        self.assertIsNone(r["max_replacements"])
        self.assertEqual(r["trials"],0)
