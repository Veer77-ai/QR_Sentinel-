
import pandas as pd

# Load dataset
df = pd.read_csv("dataset.csv")

# Separate input features
X = df.drop("label", axis=1)

# Separate target labels
y = df["label"]

# Display input features
print("\n--- Input Features (X) ---")
print(X.head())

# Display target labels
print("\n--- Target Labels (y) ---")
print(y.head())

# Display class distribution
print("\n--- Label Distribution ---")
print(y.value_counts())

print("\nDataset preparation completed!")
