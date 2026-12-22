
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# 1. Load dataset
df = pd.read_csv("environment_labeled.csv")

# 2. Keep only our three reliable classes
selected_labels = [
    "Normal",
    "Low_Light",
    "High_Temperature"
]

df = df[df["label"].isin(selected_labels)].copy()

# 3. Select reliable sensor features
features = ["temperature", "light"]

X = df[features]
y = df["label"]

# 4. Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# 5. Create Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=5,
    random_state=42,
    class_weight="balanced"
)

# 6. Train model
print("Training AI model...")
model.fit(X_train, y_train)

# 7. Evaluate model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\n========== MODEL RESULTS ==========")
print(f"Accuracy: {accuracy * 100:.2f}%")

print("\nClassification Report:")
print(classification_report(y_test, predictions))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions, labels=model.classes_))

print("\nClass order:")
print(model.classes_)

# 8. Save model and feature information
joblib.dump(
    {
        "model": model,
        "features": features
    },
    "environment_model.pkl"
)

print("\nAI model saved as environment_model.pkl")
print("Training complete!")
