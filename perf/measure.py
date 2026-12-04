"""Measure parse_orders latency and write {"p95_ms": ...} to the given JSON file.

Usage: python -m perf.measure perf/current.json
"""
import gc
import json
import sys
import time

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]
RUNS = 200     # timed calls per round
ROUNDS = 3     # shared CI machines are noisy: keep the quietest round
WARMUP = 30


def one_round():
    gc.collect()
    gc.disable()  # keep garbage collection pauses out of the timings
    times_ms = []
    for _ in range(RUNS):
        start = time.perf_counter()
        parse_orders(SAMPLE)
        times_ms.append((time.perf_counter() - start) * 1000)
    gc.enable()
    times_ms.sort()
    return times_ms


for _ in range(WARMUP):  # warm up caches so the first timed runs are not outliers
    parse_orders(SAMPLE)

rounds = [one_round() for _ in range(ROUNDS)]
# 95th percentile of 200 sorted values sits at index int(0.95 * 200) - 1
p95_per_round = [times[int(0.95 * RUNS) - 1] for times in rounds]
p95 = min(p95_per_round)

with open(sys.argv[1], "w") as handle:
    json.dump({"p95_ms": round(p95, 4)}, handle)
print(f"p95 = {p95:.3f} ms (best of {ROUNDS} rounds x {RUNS} runs) -> {sys.argv[1]}")
