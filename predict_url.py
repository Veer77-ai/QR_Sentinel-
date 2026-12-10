
import joblib
import pandas as pd

from url_features import extract_url_features

# Load the trained model
model = joblib.load("qr_sentinel_model.pkl")


def predict_url(url):

    # Extract features from URL
    features = extract_url_features(url)

    # Convert features into DataFrame
    input_data = pd.DataFrame([features])

    # Predict URL safety
    prediction = model.predict(input_data)[0]

    if prediction == 1:
        return "Suspicious"
    else:
        return "Safe"
