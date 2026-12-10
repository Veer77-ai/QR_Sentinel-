
import streamlit as st
from qr_decoder import decode_qr
from url_features import extract_url_features
from predict_url import predict_url

# Page configuration
st.set_page_config(
    page_title="QR Sentinel",
    page_icon="🛡️",
    layout="centered"
)

# Application heading
st.title("🛡️ QR Sentinel")

st.subheader("QR Code and Phishing URL Detection System")

st.write(
    "Upload a QR code image to inspect its contents "
    "and identify potentially suspicious URLs."
)

st.divider()

# QR image upload section
st.header("📷 Upload QR Code")

uploaded_file = st.file_uploader(
    "Choose a QR code image",
    type=["png", "jpg", "jpeg", "webp"]
)

# Display uploaded image
if uploaded_file is not None:

    st.success("QR image uploaded successfully!")

    st.image(
        uploaded_file,
        caption="Uploaded QR Code",
        use_container_width=True
    )

   # Decode uploaded QR code
    st.subheader("QR Code Analysis")

    decoded_data = decode_qr(uploaded_file)

    if decoded_data:
       st.success("QR Code decoded successfully!")
       st.write("Decoded content:")
       st.code(decoded_data)
           # Analyse URL
       if decoded_data.startswith(("http://", "https://")):

        features = extract_url_features(decoded_data)

        st.subheader("URL Analysis")
        st.json(features)
        st.subheader("ML-Based URL Prediction")

        prediction = predict_url(decoded_data)
        if prediction == "Safe":
           st.success("This URL appears SAFE.")
        else:
           st.error("Warning! This URL may be SUSPICIOUS.")

       else:
        st.info("This QR code does not contain a web URL.")   
    else:
       st.error("No QR code detected in this image.")
else:
    st.info("Please upload a QR code image to begin.")

