import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient
from app.main import app, demo
from app.rank_local import run_local, CUTOFF
from app.validation import metrics, evaluate, sensitivity
from app.features import build_features
from app.ranking import rank_snapshot

HEADER = "asset_id,window_start,window_end,breakdown,link_verified\n"
A = "A,2026-06-01,2026-06-30,1,1\n"
B = "B,2026-06-01,2026-06-30,0,1\n"


class ValidationTests(unittest.TestCase):
    def test_budget(self):
        result = metrics(list("ABC"), dict(A=0,B=1,C=1), 2)
        self.assertEqual(result["precision"], .5)
        self.assertEqual(result["recall"], .5)
        self.assertAlmostEqual(result["ndcg"], .3868528072)

    def test_no_events(self):
        result = metrics(["A"], {"A":0}, 20)
        self.assertIsNone(result["recall"])
        self.assertIsNone(result["ndcg"])

    def test_bad_ranking(self):
        for order in [["A"], ["A","A"], ["A","C"]]:
            with self.assertRaises(ValueError):
                metrics(order, dict(A=1,B=0), 2)

    def test_invalid_outcomes(self):
        snap = dict(candidate_baselines={}, candidate_ranking=[dict(asset_id=x) for x in "AB"])
        with TemporaryDirectory() as d:
            path = Path(d)/"labels.csv"
            for rows in [A, A+A+B, A+B.replace("06-01","05-31"),
                         A+B.replace("06-30","06-29"), A+B.replace(",0,1",",0,0"),
                         A+B.replace(",0,1",",2,1"), A+B.replace("B","C")]:
                path.write_text(HEADER+rows)
                with self.assertRaises(ValueError):
                    evaluate(snap,path,CUTOFF)

    def test_integrated_report(self):
        with TemporaryDirectory() as d:
            m,l,c,o,n,y=[Path(d)/x for x in "mlcony"]
            m.write_text("asset_id,rated_kva\nA,100\nB,50\n")
            l.write_text("asset_id,observed_on,peak_kva\nA,2026-05-01,104\n")
            c.write_text("asset_id\nB\nA\n")
            n.write_text("notification_id,observed_on,event_type,work_note\nN,2026-05-01,preventive,no oil leak\n")
            y.write_text(HEADER+A+B)
            with self.assertRaises(ValueError):
                run_local(m,l,c,o,2,n,y,3)
            run_local(m,l,c,o,2,n,y,2)
            report=json.loads(o.read_text())
            self.assertEqual(report["fleet_notes"]["uncertain_mentions"],{"oil_leak":1})
            self.assertNotIn("no oil leak",o.read_text())
            self.assertEqual(set(report["evaluation"]["scores"]),{"loading","engineering","hybrid"})
            self.assertEqual(report["evaluation"]["scores"]["hybrid"]["hits"],1)

    def test_missing_load_stress(self):
        for stride in (1,2,5,10):
            rows=[dict(asset_id=str(i),rated_kva=100,peak_kva=i if i%stride else None) for i in range(100)]
            snap=rank_snapshot(build_features(rows))
            self.assertEqual(snap["unknown_candidates"],100//stride)
            self.assertTrue(all(r["hybrid_score"] is None for r in snap["candidate_ranking"][-100//stride:]))
            self.assertEqual(sensitivity(snap)["anomaly_weights"]["0.15"]["max_rank_change"],0)

    def test_http(self):
        with TestClient(app) as client:
            self.assertEqual(client.get("/health").json()["data_mode"],"synthetic")
            for size in (0,330):
                self.assertEqual(client.get(f"/demo/ranking?limit={size}").status_code,422)
            data=client.get("/demo/ranking?limit=329").json()
            self.assertEqual(len({x["asset_id"] for x in data["ranking"]}),329)
            self.assertEqual(len(client.get("/demo/ranking").json()["ranking"]),20)
            self.assertEqual(data["model_status"],"fitted_snapshot")

    def test_paired_gain_and_no_events(self):
        a,b = dict(asset_id="A"),dict(asset_id="B")
        snap=dict(candidate_baselines={"loading":[b,a]},candidate_ranking=[a,b])
        with TemporaryDirectory() as d:
            path=Path(d)/"labels.csv"
            path.write_text(HEADER+A+B)
            result=evaluate(snap,path,CUTOFF,k=1)
            self.assertEqual(result["hybrid_minus_baseline"]["loading"]["hits"],1)
            path.write_text(HEADER+A.replace(",1,1",",0,1")+B)
            result=evaluate(snap,path,CUTOFF,k=1)
            self.assertEqual(result["status"],"no_breakdowns")
            self.assertIsNone(result["hybrid_minus_baseline"]["loading"]["recall"])

    def test_unscored_failure_cannot_be_a_hit(self):
        result = metrics(["A","B"], {"A":0,"B":1}, 20, unknown={"B"})
        self.assertEqual(result["hits"],0)
        self.assertEqual(result["unscored_positives"],1)
        self.assertEqual(result["inspected"],1)
        self.assertEqual(result["unfilled_slots"],19)
        self.assertEqual(result["recall"],0)

    def test_missing_positive_stays_in_ideal_ranking(self):
        result = metrics(["A","B"], {"A":1,"B":1}, 2, unknown={"B"})
        self.assertAlmostEqual(result["ndcg"],.6131471928)
        self.assertEqual(result["recall"],.5)
        self.assertEqual(result["precision"],1)

    def test_no_evidence_no_inspections(self):
        snap=rank_snapshot(build_features([
            dict(asset_id=x,rated_kva=100,peak_kva=None) for x in "AB"]))
        with TemporaryDirectory() as d:
            path=Path(d)/"labels.csv"
            path.write_text(HEADER+A+B)
            result=evaluate(snap,path,CUTOFF)
        self.assertEqual(result["status"],"no_scored_candidates")
        self.assertEqual(sensitivity(snap)["selected"],0)
        for scores in result["by_budget"].values():
            for score in scores.values():
                self.assertEqual(score["hits"],0)
                self.assertIsNone(score["precision"])

    def test_budget_curve_excludes_unknown_for_every_method(self):
        snap=rank_snapshot(build_features([
            dict(asset_id=x,rated_kva=100,peak_kva=90 if x=="B" else None)
            for x in "AB"]))
        with TemporaryDirectory() as d:
            path=Path(d)/"labels.csv"
            path.write_text(HEADER+A+B)
            result=evaluate(snap,path,CUTOFF,k=1)
        self.assertEqual(set(result["by_budget"]),{"1","5","10","20","50"})
        for scores in result["by_budget"].values():
            for score in scores.values():
                self.assertEqual(score["inspected"],1)
                self.assertEqual(score["hits"],0)
