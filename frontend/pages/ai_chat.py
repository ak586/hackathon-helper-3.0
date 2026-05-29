import streamlit as st
import requests

from frontend.utils.session import require_login, get_token
from frontend.utils.api_client import chat_with_ai
from frontend.components.ui import render_sidebar, page_header, error_banner, success_banner
import os

st.set_page_config(page_title="AI Intelligence Dashboard", page_icon="📈", layout="wide")
require_login()
render_sidebar()

# CSS for better UI
st.markdown("""
<style>
.metric-card {
    background-color: #1e1e1e;
    border-radius: 10px;
    padding: 20px;
    margin-bottom: 20px;
    border: 1px solid #333;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}
.metric-title {
    color: #888;
    font-size: 14px;
    font-weight: 600;
    text-transform: uppercase;
    margin-bottom: 10px;
}
.metric-value {
    color: #fff;
    font-size: 24px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

page_header("📈 Customer Review Intelligence", "Analyze reviews, PDFs, and images with AI")

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

# --- Tabs ---
tab1, tab2, tab3 = st.tabs(["📊 Review Analytics", "📄 Document RAG", "💬 AI Assistant"])

with tab1:
    st.subheader("Upload CSV Reviews")
    st.markdown("Upload a CSV file containing customer reviews to generate sentiment and actionable insights.")
    
    uploaded_csv = st.file_uploader("Upload Reviews (CSV)", type=["csv"], key="csv_upload")
    
    if uploaded_csv:
        if st.button("Analyze Reviews", type="primary"):
            with st.spinner("Analyzing customer sentiments and trends..."):
                try:
                    headers = {"Authorization": f"Bearer {get_token()}"}
                    files = {"file": (uploaded_csv.name, uploaded_csv, "text/csv")}
                    response = requests.post(f"{BACKEND_URL}/ai/upload/csv", headers=headers, files=files, verify=False)
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.success("Analysis Complete!")
                        st.markdown("### AI Insights")
                        st.markdown(data["analysis"])
                    else:
                        error_banner(f"Error: {response.json().get('detail', 'Unknown error')}")
                except Exception as e:
                    error_banner(f"Upload failed: {str(e)}")

with tab2:
    st.subheader("Knowledge Base Upload")
    st.markdown("Upload PDFs or Images to build your RAG knowledge base. You can then ask questions in the AI Assistant tab.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_pdf = st.file_uploader("Upload Document (PDF)", type=["pdf"], key="pdf_upload")
        if uploaded_pdf and st.button("Process PDF", key="btn_pdf"):
            with st.spinner("Extracting and embedding PDF..."):
                try:
                    headers = {"Authorization": f"Bearer {get_token()}"}
                    files = {"file": (uploaded_pdf.name, uploaded_pdf, "application/pdf")}
                    response = requests.post(f"{BACKEND_URL}/ai/upload/pdf", headers=headers, files=files, verify=False)
                    
                    if response.status_code == 200:
                        success_banner(response.json()["message"])
                    else:
                        error_banner(f"Error: {response.json().get('detail', 'Unknown error')}")
                except Exception as e:
                    error_banner(f"Upload failed: {str(e)}")
                    
    with col2:
        uploaded_image = st.file_uploader("Upload Screenshot (PNG/JPG)", type=["png", "jpg", "jpeg"], key="img_upload")
        if uploaded_image and st.button("Process Image", key="btn_img"):
            with st.spinner("Extracting text from image via OCR..."):
                try:
                    headers = {"Authorization": f"Bearer {get_token()}"}
                    mime_type = "image/png" if uploaded_image.name.endswith(".png") else "image/jpeg"
                    files = {"file": (uploaded_image.name, uploaded_image, mime_type)}
                    response = requests.post(f"{BACKEND_URL}/ai/upload/image", headers=headers, files=files, verify=False)
                    
                    if response.status_code == 200:
                        data = response.json()
                        success_banner(data["message"])
                        with st.expander("Extracted Text"):
                            st.text(data["extracted_text"])
                    else:
                        error_banner(f"Error: {response.json().get('detail', 'Unknown error')}")
                except Exception as e:
                    error_banner(f"Upload failed: {str(e)}")

with tab3:
    st.subheader("Ask Questions")
    st.markdown("Ask anything based on the uploaded reviews and documents.")
    
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = None

    # Chat UI container
    chat_container = st.container(height=400)
    
    with chat_container:
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    if prompt := st.chat_input("Ask a question about the reviews or documents..."):
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        
        with chat_container:
            with st.chat_message("user"):
                st.markdown(prompt)
                
            with st.chat_message("assistant"):
                with st.spinner("Searching knowledge base..."):
                    try:
                        result = chat_with_ai(
                            get_token(),
                            prompt,
                            st.session_state.conversation_id,
                        )
                        reply = result["reply"]
                        st.session_state.conversation_id = result.get("conversation_id")
                        st.markdown(reply)
                        st.session_state.chat_history.append({"role": "assistant", "content": reply})
                    except ValueError as e:
                        error_banner(str(e))
                    except Exception as e:
                        error_banner(f"AI service error: {e}")

    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.session_state.conversation_id = None
            st.rerun()
