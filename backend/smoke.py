"""Run against the packaged Spring service and live synthetic ML service."""
import json
import time
from urllib.request import urlopen
from urllib.error import HTTPError, URLError


def get(path, expected=200):
    try:
        with urlopen("http://127.0.0.1:8080/api/v1/"+path,timeout=10) as r:
            assert r.status == expected
            return json.load(r)
    except HTTPError as exc:
        assert exc.code == expected, (path,exc.code)
        assert "error" in json.load(exc)


for attempt in range(60):
    try:
        get("inspection-plan?budget=0",400)
        break
    except URLError:
        time.sleep(1)
else:
    raise RuntimeError("Spring failed to start")
rows=get("transformers")["ranking"]
assert len(rows)==329
quality=get("quality")
assert quality["needsData"]==29 and quality["observed"]==300
assert get("transformers/"+rows[0]["asset_id"])["asset"]==rows[0]
get("transformers/missing",404)
get("inspection-plan?budget=bad",400)
get("inspection-plan?budget=330",400)
from audit_demo import check
for result in check(rows):
    k=result["slots"]
    plan=get("inspection-plan?budget="+str(k))
    assert sum(r["loading_score"]>1 for r in plan["selected"])==result["above_rating"]
    assert plan["selected"]==rows[:min(k,300)]
    assert plan["unfilled"]==max(0,k-300)
    assert all(a["hybrid_score"] is not None for a in plan["selected"])
print("Verified Spring to FastAPI integration, 329 candidates, independent score check, seven budgets and error responses")
