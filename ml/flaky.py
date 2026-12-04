"""Find flaky tests by counting pass/fail flips across re-runs."""
from pathlib import Path

import pandas as pd

ML_DIR = Path(__file__).resolve().parent
THRESHOLD = 0.20

df = pd.read_csv(ML_DIR / "test_runs.csv").sort_values(["test", "run"])
df["fail"] = (df["result"] == "fail").astype(int)

# A flip is a run whose result differs from the previous run of the same test
flips = df.groupby("test")["fail"].apply(lambda s: int((s.diff().fillna(0) != 0).sum()))
runs = df.groupby("test")["run"].count()
rate = (flips / (runs - 1)).sort_values(ascending=False)

print(f"{'test':16s} {'flips':>5s} {'flip_rate':>10s}")
for test, value in rate.items():
    print(f"{test:16s} {flips[test]:5d} {value:10.2f}")

flaky = [test for test, value in rate.items() if value >= THRESHOLD]
with open("quarantine.txt", "w") as handle:
    handle.write("".join(f"{test}\n" for test in flaky))
names = ", ".join(flaky) or "none"
print(f"\nQuarantined {len(flaky)} test(s) (flip rate >= {THRESHOLD}): {names}")
