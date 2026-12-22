"""Evaluate the saved model on separately collected, labeled CSV data."""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix


DATA_FILE = Path("environment_test.csv")
MODEL_FILE = Path("environment_model.pkl")


def main() -> None:
    if not DATA_FILE.exists():
        raise SystemExit(f"Test data not found: {DATA_FILE}")
    if not MODEL_FILE.exists():
        raise SystemExit(f"Saved model not found: {MODEL_FILE}")

    data = pd.read_csv(DATA_FILE)
    bundle = joblib.load(MODEL_FILE)
    model = bundle["model"]
    features = bundle["features"]

    required = [*features, "label"]
    missing = [column for column in required if column not in data.columns]
    if missing:
        raise SystemExit(f"Test data is missing columns: {', '.join(missing)}")

    data = data.dropna(subset=required)
    if data.empty:
        raise SystemExit("No complete labeled samples are available.")

    actual = data["label"].astype(str)
    predicted = model.predict(data[features])
    present = sorted(actual.unique())
    labels = sorted(set(present) | set(model.classes_))

    print("========== INDEPENDENT EVALUATION ==========")
    print(f"File: {DATA_FILE}")
    print(f"Complete samples: {len(data)}")
    print("Actual class counts:")
    print(actual.value_counts().sort_index().to_string())
    print("\nClassification report (classes absent from this collection have no test evidence):")
    print(classification_report(actual, predicted, labels=labels, zero_division=0))
    print("Confusion matrix; rows are actual, columns are predicted:")
    print(pd.DataFrame(confusion_matrix(actual, predicted, labels=labels),
                       index=labels, columns=labels).to_string())

    absent = sorted(set(model.classes_) - set(present))
    if absent:
        print("\nNOT EVALUATED: " + ", ".join(absent))
        print("Collect independent samples for each of these conditions before claiming full-class accuracy.")


if __name__ == "__main__":
    main()
