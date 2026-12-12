import cv2
import numpy as np
from typing import Union, BinaryIO


def decode_qr_image(image_bytes: bytes) -> str | None:
    """
    Decodes a QR code directly from raw image bytes in memory.
    Matches the exact interface expected by the FastAPI backend (ml_bridge.py).
    """
    if not image_bytes:
        return None

    # Convert bytes into a NumPy array and decode into an OpenCV image
    image_array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    # Guard against corrupted files or unsupported formats
    if image is None:
        return None

    detector = cv2.QRCodeDetector()

    # 1. Primary pass on color image
    data, points, _ = detector.detectAndDecode(image)
    if data:
        return data.strip()

    # 2. Fallback pass on grayscale image (helps with low-contrast QR codes)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    data, points, _ = detector.detectAndDecode(gray)
    if data:
        return data.strip()

    return None


def decode_qr(source: Union[bytes, str, BinaryIO]) -> str | None:
    """
    Flexible wrapper that accepts raw bytes, a file path string,
    or a file-like object (Streamlit UploadedFile / BytesIO).
    """
    if isinstance(source, bytes):
        image_bytes = source
    elif isinstance(source, str):
        with open(source, "rb") as f:
            image_bytes = f.read()
    elif hasattr(source, "getvalue"):
        image_bytes = source.getvalue()
    elif hasattr(source, "read"):
        image_bytes = source.read()
    else:
        return None

    return decode_qr_image(image_bytes)