import unittest
from datetime import date,timedelta
from app.history import score

class ScoreIntegrityTest(unittest.TestCase):
    def test_future_events_cannot_change_scores(self):
        cutoff=date(2026,5,31)
        baseline={"a":{cutoff:1.0}}
        contaminated={"a":{cutoff:1.0,cutoff+timedelta(days=1):100.0}}
        self.assertEqual(score({"a","b"},baseline,{},cutoff),score({"a","b"},contaminated,{},cutoff))

    def test_contributions_reconcile(self):
        cutoff=date(2026,5,31)
        rows,_=score({"a","b","c","d"},{"a":{cutoff:1.0},"b":{cutoff:0.5}},{"a":1.2,"c":0.8},cutoff)
        for row in rows:
            if row["engineering_score"] is None:
                self.assertIsNone(row["feature_contributions"])
            else:
                self.assertAlmostEqual(sum(row["feature_contributions"].values()),row["engineering_score"])
