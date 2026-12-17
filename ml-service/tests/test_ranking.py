import unittest
from app.features import build_features
from app.ranking import rank_snapshot

def features(n=32):
    return build_features([{"asset_id":f"X{i:04}","rated_kva":100,
                            "peak_kva":None if i%11==0 else 40+(i%71)*2}
                           for i in range(n)])

class RankingTest(unittest.TestCase):
    def test_full_scale_synthetic(self):
        data=features(1151)
        ids=[x["asset_id"] for x in data[::3]][:329]
        r=rank_snapshot(data,ids,329)
        self.assertEqual(len(r["fleet_ranking"]),1151)
        self.assertEqual(len(r["candidate_ranking"]),329)
        self.assertEqual({x["asset_id"] for x in r["candidate_ranking"]},set(ids))
        self.assertEqual([x["rank"] for x in r["candidate_ranking"]],list(range(1,330)))
        self.assertEqual(r["unknown_candidates"],sum(x["loading_ratio"] is None for x in data if x["asset_id"] in ids))
    def test_deterministic(self):
        data=features()
        ids=[x["asset_id"] for x in data][::2]
        self.assertEqual(rank_snapshot(data,ids),rank_snapshot(data[::-1],ids[::-1]))
    def test_missing_separate(self):
        r=rank_snapshot(features())
        self.assertIn("X0000",r["data_review_queue"])
        unknown=[x for x in r["fleet_ranking"] if x["asset_id"]=="X0000"][0]
        self.assertIsNone(unknown["hybrid_score"])
        self.assertEqual(unknown["recommended_review"],"data_collection")
    def test_candidate_validation(self):
        data=features()
        for ids in (["X0001","X0001"],["not-present"],[""]):
            with self.assertRaises(ValueError): rank_snapshot(data,ids)
        with self.assertRaises(ValueError): rank_snapshot(data,["X0001"],2)
    def test_bounded_hybrid(self):
        for row in rank_snapshot(features(100))["fleet_ranking"]:
            if row["hybrid_score"] is not None:
                self.assertGreaterEqual(row["hybrid_score"],row["engineering_score"])
                self.assertLessEqual(row["hybrid_score"],100)
                if row["loading_score"]<=.8:
                    self.assertEqual(row["anomaly_bonus"],0)
    def test_small_reference_fallback(self):
        for row in rank_snapshot(features(5))["fleet_ranking"]:
            self.assertEqual(row["hybrid_score"],row["engineering_score"])
    def test_candidate_reference_independent(self):
        data=features(60)
        a=rank_snapshot(data,["X0001"])
        b=rank_snapshot(data,["X0001","X0002"])
        self.assertEqual(a["fleet_ranking"],b["fleet_ranking"])
        self.assertEqual(a["reference_count"],b["reference_count"])
