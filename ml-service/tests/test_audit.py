import unittest
from app.audit import audit_assets

class AuditTest(unittest.TestCase):
    def test_coverage(self):
        rows = [{"asset_id":"A","rated_kva":100,"peak_kva":120},{"asset_id":"B","rated_kva":50,"peak_kva":None}]
        report = audit_assets(rows, {"assets":2,"matched_assets":1,"unmatched_observations":0})
        self.assertEqual(report["coverage"], .5)
        self.assertEqual(report["above_rating"], 1)
        self.assertEqual(report["missing_loading"], 1)
        self.assertEqual(report["loading_ratio"]["median"], 1.2)
    def test_empty(self):
        report = audit_assets([], {"assets":0,"matched_assets":0,"unmatched_observations":0})
        self.assertIsNone(report["coverage"])
        self.assertIsNone(report["loading_ratio"])
    def test_inconsistent(self):
        with self.assertRaises(ValueError):
            audit_assets([], {"assets":1,"matched_assets":0,"unmatched_observations":0})
