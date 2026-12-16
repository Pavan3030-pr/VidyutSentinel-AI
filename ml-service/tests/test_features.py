import unittest
from app.features import build_features

def asset(key, rating, peak):
    return {"asset_id":key,"rated_kva":rating,"peak_kva":peak}

class FeatureTest(unittest.TestCase):
    def test_normalization(self):
        rows = build_features([asset("A",100,120),asset("B",50,60)])
        self.assertEqual(rows[0]["loading_ratio"],rows[1]["loading_ratio"])
        self.assertAlmostEqual(rows[0]["overload_excess"],.2)
    def test_missing_not_zero(self):
        a,b = build_features([asset("A",100,None),asset("B",100,0)])
        self.assertIsNone(a["loading_ratio"])
        self.assertIsNone(a["overload_excess"])
        self.assertEqual(a["loading_missing"],1)
        self.assertEqual(b["loading_ratio"],0)
    def test_peer_baseline(self):
        rows = build_features([asset("A",100,50),asset("B",100,80),asset("C",100,120),asset("D",50,40)])
        self.assertAlmostEqual(rows[2]["peer_median_delta"],.4)
        self.assertIsNone(rows[3]["peer_median_delta"])
    def test_deterministic(self):
        rows = [asset("B",100,90),asset("A",100,80)]
        self.assertEqual(build_features(rows),build_features(rows[::-1]))
    def test_duplicate(self):
        with self.assertRaises(ValueError): build_features([asset("A",100,80)]*2)
    def test_invalid(self):
        with self.assertRaises(ValueError): build_features([asset("A",0,80)])
    def test_empty(self):
        self.assertEqual(build_features([]),[])
