import streamlit as st
import requests

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="Sentiment Analyzer",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ---------- CUSTOM CSS ----------
st.markdown("""
<style>
body {
    background: linear-gradient(135deg, #6e8efb, #a777e3);
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}
div.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
h1, h2, h3, h4 {
    color: rgba(255,255,255,0.95);
    text-align: center;
}
.stButton button {
    border: none;
    padding: 0.6rem 1.2rem;
    border-radius: 12px;
    font-weight: 600;
    font-size: 1rem;
    color: white;
    cursor: pointer;
    backdrop-filter: blur(10px);
    box-shadow: 0 2px 8px rgba(0,0,0,0.15);
    transition: all 0.3s ease;
}
.stButton button:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0,0,0,0.3);
}
div[data-testid="stForm"] {
    backdrop-filter: blur(20px);
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 16px;
    padding: 2rem;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}
textarea, input {
    background: rgba(255,255,255,0.12) !important;
    color: white !important;
    border: 1px solid rgba(255,255,255,0.3) !important;
    border-radius: 8px !important;
}
.stTextInput>div>div>input {
    color: white !important;
}
.stTextArea textarea {
    color: white !important;
}
.stMarkdown p {
    color: rgba(255,255,255,0.95);
}
</style>
""", unsafe_allow_html=True)

# ----------  APP LOGIC ----------
BASE_URL = "http://localhost:8080"

if "token" not in st.session_state:
    st.session_state.token = None
if "result" not in st.session_state:
    st.session_state.result = None

st.markdown("<h1>🧠 Sentiment Analyzer</h1>", unsafe_allow_html=True)

# ----------  LOGIN ----------
if not st.session_state.token:
    with st.form("login_form"):
        st.subheader("Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign In ✨")

        if submitted:
            try:
                resp = requests.post(f"{BASE_URL}/login", json={"username": username, "password": password})
                resp.raise_for_status()
                st.session_state.token = resp.json()["token"]
                st.success("✅ Logged in successfully!")
            except requests.RequestException as e:
                msg = e.response.json()["error"] if e.response else "Server not reachable"
                st.error(f"❌ Login failed: {msg}")

# ---------- PREDICTION ----------
if st.session_state.token:
    st.markdown("<h2>Analyze Sentiment</h2>", unsafe_allow_html=True)
    text = st.text_area("Enter text here...", placeholder="Type something like 'I love coding in Go!'")

    col1, col2 = st.columns(2)
    endpoint = None
    with col1:
        if st.button("💎 Free Mode"):
            endpoint = "predict_free"
    with col2:
        if st.button("⚡ Advanced Mode"):
            endpoint = "predict_advanced"

    if endpoint:
        try:
            resp = requests.post(
                f"{BASE_URL}/api/{endpoint}",
                json={"text": text},
                headers={"Authorization": f"Bearer {st.session_state.token}"}
            )
            resp.raise_for_status()
            st.session_state.result = resp.json()
        except requests.RequestException as e:
            msg = e.response.json()["error"] if e.response else "Server error"
            st.error(f"❌ Prediction failed: {msg}")

    if st.session_state.result:
        res = st.session_state.result
        st.markdown("---")
        st.markdown(f"<h3>🧾 Results</h3>", unsafe_allow_html=True)
        st.markdown(f"**Text:** {res.get('input_text', 'N/A')}")
        st.markdown(f"**Sentiment:** {res.get('predicted_sentiment', 'N/A')}")
        if "confidence_score" in res:
            st.markdown(f"**Confidence:** {round(100*res['confidence_score'], 2)}%")

    if st.button("Logout"):
        st.session_state.clear()
        st.success("You are logged out!")

# ---------- FOOTER ----------
st.markdown("<p style='text-align:center; opacity:0.8;'>Made with 💜 using Go + Streamlit</p>", unsafe_allow_html=True)
