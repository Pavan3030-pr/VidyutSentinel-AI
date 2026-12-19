import unittest
from app.replay import metrics

class ReplayMetricsTest(unittest.TestCase):
    def test_perfect(self):
        m=metrics(["a","b","c"],{"a","b"},2)
        self.assertEqual((m["precision"],m["recall"],m["ndcg"]),(1,1,1))
    def test_partial(self):
        m=metrics(["x","a"],{"a","b"},2)
        self.assertEqual((m["precision"],m["recall"]),(0.5,0.5))
        self.assertGreater(m["ndcg"],0)
        self.assertLess(m["ndcg"],1)
    def test_empty(self):
        self.assertIsNone(metrics([],set(),5)["recall"])
    def test_duplicate_and_invalid_budget_rejected(self):
        with self.assertRaises(ValueError):
            metrics(["a","a"],{"a"},2)
        with self.assertRaises(ValueError):
            metrics(["a"],{"a"},0)
