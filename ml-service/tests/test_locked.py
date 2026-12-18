import json
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from app.locked import assess, seal


class LockedReportTests(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.report=Path(tmp.name)/"report.json"
        self.labels=Path(tmp.name)/"verified-outcomes.csv"
        rows=[dict(asset_id=str(i),rank=i+1,hybrid_score=329-i,engineering_score=i,
                   evidence_status="observed") for i in range(329)]
        rows[-1].update(hybrid_score=None,engineering_score=None,evidence_status="unknown")
        self.payload=dict(history_mode=True,cutoff="2026-05-31",ranking=rows,
                          forecast_window=["2026-06-01","2026-06-30"])
        self.payload["ranking_digest"]=seal(self.payload)
        self.report.write_text(json.dumps(self.payload))
        self.labels.write_text("asset_id,window_start,window_end,breakdown,link_verified\n"+
            "".join(f"{i},2026-06-01,2026-06-30,{int(i in (0,328))},1\n" for i in range(329)))

    def test_fixed_ranking(self):
        result=assess(self.report,self.labels)["evaluation"]
        self.assertEqual(result["scores"]["hybrid"]["recall"],.5)
        self.assertEqual(result["scores"]["hybrid"]["unscored_positives"],1)
        self.assertEqual(result["hybrid_minus_baseline"]["base"]["hits"],1)
        self.assertEqual(json.loads(self.report.read_text()),self.payload)

    def test_wrong_window(self):
        self.labels.write_text(self.labels.read_text().replace("06-30","06-29"))
        with self.assertRaisesRegex(ValueError,"dates"):
            assess(self.report,self.labels)

    def test_altered_scores(self):
        self.payload["ranking"][0]["hybrid_score"]=330
        self.report.write_text(json.dumps(self.payload))
        with self.assertRaisesRegex(ValueError,"checksum"):
            assess(self.report,self.labels)
