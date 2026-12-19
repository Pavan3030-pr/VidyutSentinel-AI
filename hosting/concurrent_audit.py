"""Bounded read-only synthetic API concurrency test."""
import concurrent.futures
import json
import math
import statistics
import time
from urllib.request import urlopen

BASE = "https://vidyutsentinel.vercel.app/api/v1/"
def get(path):
    start = time.perf_counter()
    with urlopen(BASE + path, timeout=15) as response:
        assert response.status == 200
        result = json.load(response)
    return result, (time.perf_counter()-start)*1000

def main():
    ranking, _ = get("transformers")
    scored = [r for r in ranking["ranking"] if r["hybrid_score"] is not None]
    assert len(scored) == 300
    def check(i):
        budget = (1, 5, 20, 50, 329)[i % 5]
        result, elapsed = get("inspection-plan?budget="+str(budget))
        assert result["selected"] == scored[:budget]
        assert result["unfilled"] == max(0,budget-len(scored))
        return elapsed
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        times = sorted(pool.map(check, range(24)))
    p95 = times[math.ceil(.95*len(times))-1]
    print(json.dumps(dict(requests=len(times), concurrency=4, median_ms=statistics.median(times), p95_ms=p95, max_ms=max(times)), indent=2))
    assert p95 < 3000, "p95 exceeds 3 second acceptance threshold"

if __name__ == "__main__":
    main()
