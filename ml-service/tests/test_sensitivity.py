import unittest
from datetime import date,timedelta
from app.history import score

class SensitivityTest(unittest.TestCase):
    def test_memory_and_unknown(self):
        cutoff=date(2026,5,31)
        events={"a":{cutoff-timedelta(days=90):1.0}}
        short,_=score({"a","b"},events,{},cutoff,half_life=45)
        long,_=score({"a","b"},events,{},cutoff,half_life=180)
        self.assertLess(short[0]["hybrid_score"],long[0]["hybrid_score"])
        self.assertIsNone(short[1]["hybrid_score"])
        self.assertEqual(short[0]["activity_90d"],1)
        self.assertEqual(short[0]["activity_30d"],0)
    def test_loading_weight(self):
        cutoff=date(2026,5,31)
        low,_=score({"a"},{},{"a":1.0},cutoff,load_weight=.15)
        high,_=score({"a"},{},{"a":1.0},cutoff,load_weight=.55)
        self.assertLess(low[0]["hybrid_score"],high[0]["hybrid_score"])
