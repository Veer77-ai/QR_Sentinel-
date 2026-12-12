from qr_decoder import decode_qr_image as core_decode_qr
from predict_url import analyze_url_threat as core_analyze_url


def decode_qr_image(image_bytes: bytes) -> str | None:
    """
    Adapter function for decoding QR code bytes.
    Connects FastAPI's uploaded file bytes to Part 3's qr_decoder.py.
    """
    return core_decode_qr(image_bytes)


def analyze_url_threat(url: str) -> dict:
    """
    Adapter function for URL phishing/malicious classification.
    Connects FastAPI routes to Part 3's predict_url.py and returns the exact API contract:
    {
        "url": str,
        "verdict": "Safe" | "Malicious",
        "confidence": float,
        "features": dict
    }
    """
    return core_analyze_url(url)