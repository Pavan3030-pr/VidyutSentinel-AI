import json
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from app.notes import analyze_notes,mention_status

class NotesTest(unittest.TestCase):
    def analyze(self, records, cutoff=date(2026,5,31), start=None):
        with TemporaryDirectory() as d:
            p=Path(d)/"notes.csv"
            p.write_text("notification_id,observed_on,event_type,work_note\n"+records)
            return analyze_notes(p,cutoff,start)
    def test_categories(self):
        r=self.analyze("N1,2026-03-01,breakdown,oil leak and overheating\nN2,2026-05-01,preventive,fuse check\n")
        self.assertEqual(r["event_counts"]["breakdown"],1)
        self.assertEqual(r["keyword_mentions"]["oil_leak"],1)
        self.assertEqual(r["mentions_by_type"]["preventive"]["protection"],1)
    def test_negative_and_ambiguous(self):
        self.assertEqual(mention_status("No oil leak detected")["oil_leak"],"uncertain")
        self.assertEqual(mention_status("Overload ruled out")["overload"],"uncertain")
    def test_count_once(self):
        self.assertEqual(self.analyze("N1,2026-03-01,corrective,overload overload\n")["keyword_mentions"]["overload"],1)
    def test_no_raw_text_or_ids(self):
        r=self.analyze("SECRET-ID,2026-03-01,breakdown,oil leak secret-text\n")
        self.assertNotIn("SECRET-ID",json.dumps(r))
        self.assertNotIn("secret-text",json.dumps(r))
        self.assertEqual(r["scope"],"fleet_aggregate_only")
    def test_time_window(self):
        r=self.analyze("N1,2026-03-01,breakdown,oil leak\nN2,2026-04-01,preventive,\n",start=date(2026,4,1))
        self.assertEqual(r["notifications"],1)
        self.assertEqual(r["missing_notes"],1)
    def test_future(self):
        with self.assertRaises(ValueError):
            self.analyze("N1,2026-06-01,breakdown,overload\n")
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            self.analyze("N1,2026-03-01,breakdown,overload\nN1,2026-03-01,preventive,fuse\n")
    def test_unknown_event(self):
        with self.assertRaises(ValueError):
            self.analyze("N1,2026-03-01,unknown,overload\n")
