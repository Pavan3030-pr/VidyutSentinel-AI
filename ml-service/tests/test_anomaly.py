import unittest
from app.anomaly import detect_anomalies

def rows(values):
    return [{"asset_id":f"A{i:03}","loading_ratio":v} for i,v in enumerate(values)]

class AnomalyTest(unittest.TestCase):
    def test_deterministic(self):
        data=rows([.5+i*.01 for i in range(30)]+[3.0,None])
        self.assertEqual(detect_anomalies(data),detect_anomalies(data[::-1]))
    def test_outlier_and_bounds(self):
        data=rows([.5+i*.01 for i in range(30)]+[3.0,None])
        result=detect_anomalies(data)
        self.assertEqual(result["status"],"fitted_snapshot")
        self.assertIsNone(result["scores"]["A031"])
        self.assertGreater(result["scores"]["A030"],result["scores"]["A015"])
        self.assertTrue(all(0<=s<=100 for s in result["scores"].values() if s is not None))
    def test_small_reference(self):
        r=detect_anomalies(rows([.4,.8,None]))
        self.assertEqual(r["status"],"insufficient_reference")
        self.assertTrue(all(s is None for s in r["scores"].values()))
    def test_constant_reference(self):
        r=detect_anomalies(rows([.8]*25))
        self.assertEqual(r["status"],"constant_reference")
        self.assertTrue(all(s is None for s in r["scores"].values()))
    def test_invalid_ratio(self):
        with self.assertRaises(ValueError): detect_anomalies(rows([float("nan")]))
