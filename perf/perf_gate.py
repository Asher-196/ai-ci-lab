"""Fail (exit 1) when the current p95 is more than 10% worse than the baseline."""
import json
import sys

MAX_REGRESSION = 0.10

with open("perf/baseline.json") as handle:
    baseline = json.load(handle)["p95_ms"]
with open("perf/current.json") as handle:
    current = json.load(handle)["p95_ms"]

limit = baseline * (1 + MAX_REGRESSION)
change = (current - baseline) / baseline * 100
if current > limit:
    print(f"Performance REGRESSION: baseline p95 = {baseline:.3f} ms, "
          f"current p95 = {current:.3f} ms ({change:+.1f}%, limit +{MAX_REGRESSION:.0%})")
    sys.exit(1)

print(f"Performance OK: baseline p95 = {baseline:.3f} ms, "
      f"current p95 = {current:.3f} ms ({change:+.1f}%)")
