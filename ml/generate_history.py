"""Generate synthetic build history and test re-run data."""
from pathlib import Path

import numpy as np
import pandas as pd

ML_DIR = Path(__file__).resolve().parent

rng = np.random.default_rng(42)
n = 600
df = pd.DataFrame({
    "files_changed": rng.integers(1, 40, n),
    "lines_changed": rng.integers(5, 1500, n),
    "deps_updated": rng.integers(0, 8, n),
})

# Failure score grows with every feature (weighted sum + intercept + noise)
score = (
    0.04 * df["files_changed"]
    + 0.0015 * df["lines_changed"]
    + 0.25 * df["deps_updated"]
    - 3.2
    + rng.normal(0, 0.3, n)
)
# Score -> probability -> sampled 0/1 outcome
probability = 1 / (1 + np.exp(-score))
df["failed"] = (rng.random(n) < probability).astype(int)
df.to_csv(ML_DIR / "build_history.csv", index=False)
print(f"build_history.csv: {n} builds, failure rate {df['failed'].mean():.1%}")

# 5 tests x 20 runs; three tests are flaky, two are stable
fail_chance = {
    "test_login": 0.0,
    "test_checkout": 0.35,
    "test_search": 0.0,
    "test_upload": 0.45,
    "test_payment": 0.30,
}
rows = []
for test, chance in fail_chance.items():
    for run in range(1, 21):
        result = "fail" if rng.random() < chance else "pass"
        rows.append({"test": test, "run": run, "result": result})
pd.DataFrame(rows).to_csv(ML_DIR / "test_runs.csv", index=False)
print(f"test_runs.csv: {len(rows)} rows")
