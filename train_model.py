
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# 1. Load dataset
df = pd.read_csv("dataset.csv")

# 2. Separate features and labels
X = df.drop("label", axis=1)
y = df["label"]

# 3. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# 4. Create machine learning model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# 5. Train the model
model.fit(X_train, y_train)

print("Model training completed!")

# 6. Test the model
y_pred = model.predict(X_test)

# 7. Display accuracy
accuracy = accuracy_score(y_test, y_pred)

print("\n--- Model Evaluation ---")
print("Accuracy:", accuracy * 100, "%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

# 8. Save trained model
joblib.dump(model, "qr_sentinel_model.pkl")

print("\nModel saved successfully!")
