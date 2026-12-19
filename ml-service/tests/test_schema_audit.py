import tempfile
import unittest
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq
from app.schema_audit import audit

class SchemaAuditTest(unittest.TestCase):
    def test_overlap_without_values_or_validation_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for part,values in [("train",["secret-A","secret-B",None]),("test",["secret-A","secret-C"]),("validation",["secret-A"])]:
                folder=root/part
                folder.mkdir()
                pq.write_table(pa.table({"asset_id":values}),folder/"data.parquet")
            result=audit(root)
            self.assertEqual(len(result["inventory"]),3)
            self.assertEqual(len(result["overlaps"]),1)
            self.assertEqual(result["overlaps"][0]["shared_distinct"],1)
            self.assertNotIn("secret-",str(result))
            heldout=next(x for x in result["inventory"] if x["partition"]=="validation")
            self.assertNotIn("distinct",heldout["fields"][0])

if __name__=="__main__":
    unittest.main()
