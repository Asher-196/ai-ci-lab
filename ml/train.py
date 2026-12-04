"""Train two failure-prediction models, compare them, save logistic regression."""
import warnings
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_score, recall_score
from sklearn.model_selection import train_test_split

# scipy >= 1.15 prints a harmless warning with scikit-learn 1.5.x
warnings.filterwarnings("ignore", message="Unknown solver options")

ML_DIR = Path(__file__).resolve().parent
FEATURES = ["files_changed", "lines_changed", "deps_updated"]

df = pd.read_csv(ML_DIR / "build_history.csv")
X, y = df[FEATURES], df["failed"]

# 75/25 split, stratified so both sets keep the same failure rate
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)

models = {
    "logreg": LogisticRegression(max_iter=5000),
    "forest": RandomForestClassifier(random_state=42),
}
print(f"{'model':8s} {'precision':>10s} {'recall':>8s} {'false_alarm':>12s}")
for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    precision = precision_score(y_test, pred)
    recall = recall_score(y_test, pred)
    false_alarm = fp / (fp + tn)
    print(f"{name:8s} {precision:10.3f} {recall:8.3f} {false_alarm:12.3f}")

joblib.dump(models["logreg"], ML_DIR / "model.joblib")
print("Saved logistic regression to ml/model.joblib")
