
import pandas as pd

from url_features import extract_url_features

# 1. Load raw URL dataset
df = pd.read_csv("raw_urls.csv")

# 2. Store extracted features
data = []

# 3. Extract features from every URL
for index, row in df.iterrows():

    url = row["url"]
    label = row["label"]

    features = extract_url_features(url)

    # Add label to extracted features
    features["label"] = label

    data.append(features)

# 4. Convert into DataFrame
new_df = pd.DataFrame(data)

# 5. Save processed dataset
new_df.to_csv("dataset.csv", index=False)

print("Dataset created successfully!")

print("\nDataset Shape:")
print(new_df.shape)

print("\nFirst 5 Records:")
print(new_df.head())

print("\nLabel Distribution:")
print(new_df["label"].value_counts())
