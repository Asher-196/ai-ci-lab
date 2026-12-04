"""Score the current branch against a base ref and print LOW / MEDIUM / HIGH risk."""
import os
import subprocess
import sys
from pathlib import Path

import joblib
import pandas as pd

ML_DIR = Path(__file__).resolve().parent
FEATURES = ["files_changed", "lines_changed", "deps_updated"]
MARKER = "<!-- ai-ci-risk-report -->"


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def diff_features(base):
    """Run git diff against base and return the model features as a dict."""
    files = lines = deps = 0
    for row in git("diff", "--numstat", f"{base}...HEAD").splitlines():
        added, deleted, path = row.split("\t", 2)
        files += 1
        if added == "-":  # binary file: no line counts
            continue
        lines += int(added) + int(deleted)
        if path == "requirements.txt":
            deps += int(added)
    return {"files_changed": files, "lines_changed": lines, "deps_updated": deps}


def risk_level(probability):
    if probability < 0.30:
        return "LOW"
    if probability < 0.60:
        return "MEDIUM"
    return "HIGH"


ACTIONS = {
    "LOW": "Fast path: core tests only.",
    "MEDIUM": "Full test suite.",
    "HIGH": "Full test suite and extra review recommended.",
}

base = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
try:
    feats = diff_features(base)
except subprocess.CalledProcessError as error:
    sys.exit(f"git diff against '{base}' failed (run 'git fetch origin' first?): {error.stderr}")

model = joblib.load(ML_DIR / "model.joblib")
row = pd.DataFrame([[feats[name] for name in FEATURES]], columns=FEATURES)
probability = float(model.predict_proba(row)[0][1])
level = risk_level(probability)

# Reasons: logistic regression coefficient * feature value, largest first
contributions = model.coef_[0] * row.iloc[0].to_numpy()
reasons = sorted(zip(FEATURES, contributions), key=lambda item: item[1], reverse=True)[:2]

headline = f"Build risk: {level} ({probability:.2f})"
print(headline)
print("Top reasons:")
reason_lines = []
for name, value in reasons:
    line = f"{name} = {feats[name]} (contributes {value:+.2f} to the failure score)"
    reason_lines.append(line)
    print(f"  - {line}")

comment = [
    MARKER,
    f"## AI risk report: **{level}** ({probability:.2f})",
    "",
    f"Compared against `{base}`: {feats['files_changed']} file(s), "
    f"{feats['lines_changed']} line(s) changed, {feats['deps_updated']} dependency line(s) added.",
    "",
    "**Top reasons**",
    *[f"- {line}" for line in reason_lines],
    "",
    f"**Pipeline action:** {ACTIONS[level]}",
    "",
    "_A risk score is a guide, not a guarantee. The full suite must run before a release._",
]
Path("risk_comment.md").write_text("\n".join(comment) + "\n")
Path("risk_level.txt").write_text(level + "\n")

output_file = os.environ.get("GITHUB_OUTPUT")
if output_file:
    with open(output_file, "a") as handle:
        handle.write(f"level={level}\n")
