import unittest
from app.baselines import baseline_rankings
from app.features import build_features

def asset(key, rating, peak):
    return {"asset_id":key,"rated_kva":rating,"peak_kva":peak}

class BaselineTest(unittest.TestCase):
    def rankings(self, rows):
        return baseline_rankings(build_features(rows))
    def test_normalized_load(self):
        r=self.rankings([asset("A",100,80),asset("B",50,60)])
        self.assertEqual([x["asset_id"] for x in r["loading"]],["B","A"])
        self.assertIn("PEAK_ABOVE_RATING",r["engineering"][0]["reason_codes"])
    def test_unknown_not_zero(self):
        r=self.rankings([asset("A",100,None),asset("B",100,0)])
        for rankings in r.values():
            self.assertEqual(rankings[-1]["asset_id"],"A")
            self.assertIsNone(rankings[-1]["engineering_score"])
            self.assertEqual(rankings[-1]["evidence_status"],"unknown")
    def test_deterministic_ties(self):
        rows=[asset("B",100,80),asset("A",100,80)]
        self.assertEqual(self.rankings(rows),self.rankings(rows[::-1]))
        self.assertEqual(self.rankings(rows)["loading"][0]["asset_id"],"A")
    def test_peer_reason(self):
        rows=[asset("A",100,50),asset("B",100,80),asset("C",100,130)]
        self.assertIn("ABOVE_RATING_GROUP_MEDIAN",self.rankings(rows)["engineering"][0]["reason_codes"])
    def test_empty(self):
        self.assertEqual(baseline_rankings([]),{"loading":[],"engineering":[]})
    def test_invalid_features(self):
        for r in [-1,float("inf"),float("nan")]:
            with self.assertRaises(ValueError):
                baseline_rankings([{"asset_id":"A","loading_ratio":r}])
    def test_duplicate(self):
        row={"asset_id":"A","loading_ratio":.8}
        with self.assertRaises(ValueError): baseline_rankings([row,row])
