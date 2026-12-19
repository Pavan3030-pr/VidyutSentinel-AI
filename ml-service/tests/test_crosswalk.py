import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from app.history import verified_crosswalk

class CrosswalkTest(unittest.TestCase):
    def test_verified_only(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"mapping.csv"
            header="dt_maint_id,dt_loading_key,link_verified\n"
            p.write_text(header+"A,L,true\n")
            self.assertEqual(verified_crosswalk(p,{"A","B"}),{"L":"A"})
            for body in ("A,L,false\n","X,L,true\n","A,L,true\nB,L,true\n","A,L,true\nA,M,true\n"):
                p.write_text(header+body)
                with self.assertRaises(ValueError):
                    verified_crosswalk(p,{"A","B"})
