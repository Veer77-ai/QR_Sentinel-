import streamlit as st
from qr_decoder import decode_qr
from predict_url import analyze_url_threat
from database import init_db, save_scan, get_recent_scans, clear_history

# Initialize SQLite database on app load
init_db()

st.set_page_config(
    page_title="QR Sentinel — Quishing & Malicious URL Detector",
    page_icon="🛡️",
    layout="centered"
)

st.title("🛡️ QR Sentinel")
st.subheader("Detect Phishing & Malicious Links Hidden in QR Codes")

tab1, tab2, tab3 = st.tabs([
    "📷 Scan QR Code Image",
    "🔗 Check Direct URL",
    "📜 Scan History"
])

# --- TAB 1: QR Code Upload ---
with tab1:
    uploaded_file = st.file_uploader(
        "Upload a QR code image (PNG, JPG, JPEG, WebP)",
        type=["png", "jpg", "jpeg", "webp"]
    )

    if uploaded_file is not None:
        st.image(uploaded_file, caption="Uploaded QR Code", width=250)

        if st.button("Scan QR Code", key="scan_qr_btn"):
            decoded_url = decode_qr(uploaded_file)

            if decoded_url:
                st.info(f"**Decoded URL:** `{decoded_url}`")
                result = analyze_url_threat(decoded_url)

                save_scan(
                    scan_type="QR Image",
                    url=result["url"],
                    verdict=result["verdict"],
                    confidence=result["confidence"],
                    features=result["features"]
                )

                if result["verdict"] == "Malicious":
                    st.error(f"🚨 **Verdict: {result['verdict']}** (Confidence: {result['confidence']}%)")
                else:
                    st.success(f"✅ **Verdict: {result['verdict']}** (Confidence: {result['confidence']}%)")

                with st.expander("View URL Security Breakdown", expanded=True):
                    st.json(result["features"])
            else:
                st.warning("⚠️ Could not detect a readable QR code in this image.")

# --- TAB 2: Direct URL Input ---
with tab2:
    url_input = st.text_input("Enter a URL to inspect:", placeholder="https://example.com")

    if st.button("Analyze URL", key="scan_url_btn"):
        if url_input.strip():
            result = analyze_url_threat(url_input.strip())

            save_scan(
                scan_type="Direct URL",
                url=result["url"],
                verdict=result["verdict"],
                confidence=result["confidence"],
                features=result["features"]
            )

            if result["verdict"] == "Malicious":
                st.error(f"🚨 **Verdict: {result['verdict']}** (Confidence: {result['confidence']}%)")
            else:
                st.success(f"✅ **Verdict: {result['verdict']}** (Confidence: {result['confidence']}%)")

            with st.expander("View URL Security Breakdown", expanded=True):
                st.json(result["features"])
        else:
            st.warning("Please enter a valid URL first.")

# --- TAB 3: SQLite Scan History ---
with tab3:
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("### Recent Scans")
    with col2:
        if st.button("Clear History", key="clear_hist_btn"):
            clear_history()
            st.rerun()

    scans = get_recent_scans(limit=20)
    if scans:
        for scan in scans:
            badge = "🚨" if scan["verdict"] == "Malicious" else "✅"
            with st.expander(f"{badge} [{scan['scan_type']}] {scan['url']} — {scan['verdict']} ({scan['confidence']}%)"):
                st.caption(f"Scanned at: {scan['timestamp']}")
                st.json(scan["features"])
    else:
        st.info("No scan history recorded yet.")