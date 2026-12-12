from pathlib import Path
import joblib
import pandas as pd

from url_features import extract_url_features, extract_readable_features

# Load the trained model once at module import time using an absolute path
MODEL_PATH = Path(__file__).resolve().parent / "qr_sentinel_model.pkl"
model = joblib.load(MODEL_PATH)


def predict_url(url: str) -> str:
    """
    Backward-compatible helper returning 'Suspicious' or 'Safe'
    so existing test scripts (like test_prediction.py) continue working.
    """
    features = extract_url_features(url)
    input_data = pd.DataFrame([features])
    prediction = model.predict(input_data)[0]

    return "Suspicious" if prediction == 1 else "Safe"


def analyze_url_threat(url: str) -> dict:
    """
    Full threat analysis function matching the exact API contract
    expected by ml_bridge.py (Part 2) and the Frontend (Part 1).
    """
    clean_url = url.strip()

    # 1. Extract numerical features and preserve column order expected by the model
    raw_features = extract_url_features(clean_url)
    input_data = pd.DataFrame([raw_features])

    if hasattr(model, "feature_names_in_"):
        input_data = input_data[list(model.feature_names_in_)]

    # 2. Run prediction
    prediction = int(model.predict(input_data)[0])
    verdict = "Malicious" if prediction == 1 else "Safe"

    # 3. Calculate confidence percentage (0.0 to 100.0)
    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(input_data)[0]
        confidence = round(float(max(probabilities)) * 100, 1)
    else:
        confidence = 100.0

    # 4. Return exact contract dictionary
    return {
        "url": clean_url,
        "verdict": verdict,
        "confidence": confidence,
        "features": extract_readable_features(clean_url)
    }