"""Read-only audit of the public synthetic deployment; no private inputs."""
import argparse
import json
import math
import statistics
import time
from urllib.request import urlopen, Request
from urllib.error import HTTPError

def audit(base, repeats):
    timings = []
    def request(path, expected=200, parse=True):
        start = time.perf_counter()
        try:
            response = urlopen(base.rstrip("/") + path, timeout=20)
        except HTTPError as exc:
            response = exc
        with response:
            assert response.status == expected, (path, response.status)
            raw = response.read()
            elapsed = (time.perf_counter() - start) * 1000
            timings.append(elapsed)
            return json.loads(raw) if parse else raw
    for path in ("/", "/planner.html"):
        assert b"VidyutSentinel" in request(path, parse=False), path
    assert b'id="commandCenter"' in request("/planner.html", parse=False)
    assert b'id="readiness"' in request("/planner.html", parse=False)
    assert b"function actionChecklist" in request("/desk.js", parse=False)
    assert b"function commandCenter" in request("/desk.js", parse=False)
    scenario = request("/scenario.js", parse=False)
    assert b"economicsSensitivity" in scenario
    assert b"exportEconomics" in scenario
    assert b"Illustrative assumptions" in scenario
    prefix = "/api/v1/"
    rows = request(prefix + "transformers")["ranking"]
    assert len(rows) == 329
    ids = [row["asset_id"] for row in rows]
    assert len(set(ids)) == len(ids)
    assert all(i.startswith("DEMO-") for i in ids)
    scored = [r for r in rows if r["hybrid_score"] is not None]
    assert len(scored) == 300
    assert all(math.isfinite(r["hybrid_score"]) for r in scored)
    for k in (1, 5, 10, 20, 50, 300, 329):
        plan = request(prefix + "inspection-plan?budget=" + str(k))
        assert plan["selected"] == scored[:k], k
        assert plan["unfilled"] == max(0, k - len(scored)), k
    for value in ("0", "330", "bad"):
        request(prefix + "inspection-plan?budget=" + value, 400)
    for path in ("transformers", "quality", "inspection-plan", "transformers/"+ids[0]):
        try:
            with urlopen(Request(base.rstrip("/") + prefix + path, method="POST", data=b"{}"), timeout=20) as response:
                raise AssertionError((path, response.status))
        except HTTPError as exc:
            assert exc.code == 405, (path, exc.code)
            assert exc.headers.get("Allow") == "GET"
    request(prefix + "transformers/DEMO-NOT-FOUND", 404)
    assert request(prefix + "transformers")["ranking"] == rows
    for _ in range(repeats):
        assert request(prefix + "transformers")["ranking"] == rows
    ordered = sorted(timings)
    return {"status": "passed", "synthetic_candidates": len(rows),
            "scored": len(scored), "requests": len(timings),
            "median_ms": round(statistics.median(timings), 2),
            "p95_ms": round(ordered[math.ceil(.95 * len(ordered)) - 1], 2),
            "max_ms": round(max(timings), 2),
            "scope": "Sequential HTTP checks, not concurrent load or browser testing"}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="https://vidyutsentinel.vercel.app")
    parser.add_argument("--repeats", type=int, default=10, choices=range(1, 31))
    args = parser.parse_args()
    print(json.dumps(audit(args.base, args.repeats), indent=2))
