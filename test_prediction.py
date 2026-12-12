import json
import cv2
import numpy as np

from qr_decoder import decode_qr_image
from url_features import extract_url_features, extract_readable_features
from predict_url import predict_url, analyze_url_threat


def generate_dummy_qr_bytes(text: str) -> bytes:
    """
    Creates an in-memory PNG image of a QR code using OpenCV's built-in QRCodeEncoder
    so we can test decode_qr_image() without needing any external image files.
    """
    encoder = cv2.QRCodeEncoder_create()
    qr_matrix = encoder.encode(text)

    # Add a white quiet-zone border and scale up so OpenCV's detector reads it cleanly
    qr_padded = cv2.copyMakeBorder(qr_matrix, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
    qr_resized = cv2.resize(qr_padded, (300, 300), interpolation=cv2.INTER_NEAREST)

    success, encoded_img = cv2.imencode(".png", qr_resized)
    assert success, "Failed to encode synthetic QR image."
    return encoded_img.tobytes()


def run_part3_tests():
    print("=" * 60)
    print("RUNNING QR_SENTINEL PART 3 (CORE ENGINE) VERIFICATION")
    print("=" * 60)

    # 1. Test URL Feature Extraction
    print("\n[1/4] Testing url_features.py...")
    test_url = "http://secure-login-verify.account-update.com"
    raw_feats = extract_url_features(test_url)
    readable_feats = extract_readable_features(test_url)

    assert len(raw_feats) == 7, f"Expected 7 model features, got {len(raw_feats)}"
    assert readable_feats["has_https"] is False
    assert readable_feats["suspicious_keywords"] is True
    print("  -> PASS: Raw model features and readable UI features extracted cleanly.")

    # 2. Test Model Inference & Contract Schema
    print("\n[2/4] Testing predict_url.py & API Contract...")
    samples = [
        "https://www.google.com",
        "https://github.com/torvalds/linux",
        "http://192.168.1.55/login/verify-password",
        "http://secure-bank-update.com/account@login"
    ]

    for url in samples:
        legacy_result = predict_url(url)
        contract_result = analyze_url_threat(url)

        # Verify exact keys promised to Member 1 & Member 2
        assert set(contract_result.keys()) == {"url", "verdict", "confidence", "features"}
        assert contract_result["verdict"] in ("Safe", "Malicious")
        assert 0.0 <= contract_result["confidence"] <= 100.0

        print(f"  -> URL: {url}")
        print(f"     Legacy: {legacy_result} | Verdict: {contract_result['verdict']} ({contract_result['confidence']}%)")

    # 3. Test QR Code Image Decoding (Valid & Invalid Bytes)
    print("\n[3/4] Testing qr_decoder.py (In-Memory Bytes)...")
    embedded_url = "http://verify-paypal-security-login.com"
    qr_bytes = generate_dummy_qr_bytes(embedded_url)

    decoded = decode_qr_image(qr_bytes)
    assert decoded == embedded_url, f"Expected '{embedded_url}', got '{decoded}'"
    print(f"  -> PASS: Decoded QR bytes -> '{decoded}'")

    # Test corrupted/non-image bytes
    invalid_decoded = decode_qr_image(b"not-a-valid-image")
    assert invalid_decoded is None, "Expected None for corrupted bytes"
    print("  -> PASS: Gracefully returned None for invalid image bytes.")

    # 4. End-to-End Part 3 Pipeline (QR Bytes -> Decode -> ML Threat JSON)
    print("\n[4/4] Testing Full End-to-End Part 3 Flow...")
    final_json_output = analyze_url_threat(decoded)
    print(json.dumps(final_json_output, indent=2))

    print("\n" + "=" * 60)
    print("ALL PART 3 TESTS PASSED! Ready to connect to Part 2 & Part 4.")
    print("=" * 60)


if __name__ == "__main__":
    run_part3_tests()