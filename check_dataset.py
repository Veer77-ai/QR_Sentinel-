
import pandas as pd

# Load dataset
df = pd.read_csv("dataset.csv")

# Display label distribution
print("\n--- Label Distribution ---")
print(df["label"].value_counts())

# Display percentage distribution
print("\n--- Label Percentages ---")
print(df["label"].value_counts(normalize=True) * 100)

# Display statistical summary
print("\n--- Statistical Summary ---")
print(df.describe())

# Check unique labels
print("\n--- Unique Labels ---")
print(df["label"].unique())
