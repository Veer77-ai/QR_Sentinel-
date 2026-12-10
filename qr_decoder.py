
import cv2
import numpy as np


def decode_qr(uploaded_file):

    # Read image bytes
    image_bytes = uploaded_file.getvalue()

    # Convert bytes into an image
    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    # Create QR detector
    detector = cv2.QRCodeDetector()

    # Decode QR code
    data, points, _ = detector.detectAndDecode(image)

    if data:
        return data

    return None
