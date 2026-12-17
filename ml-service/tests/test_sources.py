import json
import unittest
from datetime import date
from tempfile import TemporaryDirectory
from pathlib import Path
from openpyxl import Workbook
from app.rank_local import run_local


class PrivateImport(unittest.TestCase):
    def setUp(self):
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=Path(folder.name)
        self.master=self.root/"master.xlsx"
        self.loading=self.root/"load.csv"
        self.output=self.root/"result.json"
        self.mapping=self.root/"map.json"
        self.book=Workbook()
        sheet=self.book.active
        sheet.title="Inventory"
        sheet.append(["ID","Rating"])
        sheet.append(["001",.1])
        sheet.append(["002",.05])
        self.book.create_sheet("Selection").append(["asset_id"])
        for key in ("001","002"):
            self.book["Selection"].append([key])
        self.loading.write_text("asset_id,observed_on,peak_kva\n001,2026-05-01,120000\n002,2026-05-01,\n")
        self.spec={"master":{"columns":{"asset_id":"ID","rated_kva":"Rating"},
                             "unit":"MVA","sheet":"Inventory"},
                   "candidates":{"sheet":"Selection"},"loading":{"unit":"VA"}}

    def execute(self):
        self.book.save(self.master)
        self.mapping.write_text(json.dumps(self.spec))
        before=set(self.root.iterdir())
        try:
            run_local(self.master,self.loading,self.master,self.output,2,
                      expected_assets=2,mapping=self.mapping)
        finally:
            self.assertEqual(set(self.root.iterdir())-{self.output},before)
        return json.loads(self.output.read_text())

    def test_mixed_units_and_blank(self):
        report=self.execute()
        self.assertEqual(report["audit"]["missing_loading"],1)
        self.assertEqual(report["audit"]["above_rating"],1)
        first=report["ranking"]["candidate_ranking"][0]
        self.assertEqual(first["asset_id"],"001")
        self.assertAlmostEqual(first["loading_score"],1.2)

    def test_excel_dates_and_zero(self):
        self.loading=self.master
        sheet=self.book.create_sheet("Data")
        sheet.append(["asset_id","observed_on","peak_kva"])
        sheet.append(["001",date(2026,5,1),0])
        self.spec["loading"]["sheet"]="Data"
        self.assertEqual(self.execute()["audit"]["loading_ratio"]["min"],0)

    def test_bad_unit(self):
        self.spec["loading"]["unit"]="kW"
        with self.assertRaises(ValueError):
            self.execute()

    def test_sheet_required(self):
        del self.spec["master"]["sheet"]
        with self.assertRaises(ValueError):
            self.execute()

    def test_formula_rejected(self):
        self.book["Inventory"]["B2"]="=1/10"
        with self.assertRaises(ValueError):
            self.execute()

    def test_ambiguous_mapping(self):
        self.spec["master"]["columns"]["rated_kva"]="ID"
        with self.assertRaises(ValueError):
            self.execute()
