import unittest
from pathlib import Path

class FoundationTest(unittest.TestCase):
    def test_confidential_paths_ignored(self):
        root = Path(__file__).resolve().parents[2]
        rules = (root / '.gitignore').read_text().splitlines()
        for rule in ('/data/', '/private/', '/reports/', '.env', '*.xlsx'):
            self.assertIn(rule, rules)

if __name__ == '__main__':
    unittest.main()
