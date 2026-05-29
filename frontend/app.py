# frontend/app.py
# ─────────────────────────────────────────────
# Entry point — Login page
# Run: streamlit run frontend/app.py
# ─────────────────────────────────────────────
import streamlit as st

from frontend.utils.ssl_fix import apply_ssl_fixes
apply_ssl_fixes()

# ── Page config (must be first Streamlit call) ────────────────────
st.set_page_config(
    page_title="AI Hackathon Auth",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded",
)

from frontend.utils.session import init_session, is_logged_in, save_login, get_username
from frontend.utils.api_client import login_user, get_current_user, check_health
from frontend.components.ui import render_sidebar, error_banner, success_banner

init_session()
render_sidebar()

# ── Already logged in → redirect hint ────────────────────────────
if is_logged_in():
    st.title(f"👋 Welcome back, {get_username()}!")
    st.success("You are logged in.")
    st.page_link("pages/dashboard.py", label="→ Go to Dashboard", icon="📊")
    st.stop()

# ── Login Form ────────────────────────────────────────────────────
st.markdown(
    """
    <div style='text-align:center;padding:2rem 0 1rem'>
        <div style='font-size:3rem'>🤖</div>
        <h1 style='margin:0'>AI Hackathon</h1>
        <p style='color:#6c757d'>Sign in to your account</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Backend health check
if not check_health():
    st.error("⚠️ Backend is not running. Start it with: `uvicorn backend.main:app --reload`")
    st.stop()

with st.form("login_form"):
    email = st.text_input("📧 Email", placeholder="you@example.com")
    password = st.text_input("🔑 Password", type="password", placeholder="Your password")

    col1, col2 = st.columns([1, 1])
    with col1:
        remember_me = st.checkbox("Remember me")
    with col2:
        st.markdown("")  # spacer

    submitted = st.form_submit_button("Sign In", use_container_width=True, type="primary")

if submitted:
    if not email or not password:
        error_banner("Please fill in all fields.")
    else:
        with st.spinner("Signing in..."):
            try:
                token_data = login_user(email, password, remember_me)
                user_data = get_current_user(token_data["access_token"])
                save_login(
                    token_data["access_token"],
                    token_data.get("refresh_token"),
                    user_data,
                )
                success_banner(f"Welcome back, {user_data['username']}!")
                st.rerun()
            except ValueError as e:
                error_banner(str(e))
            except Exception as e:
                error_banner(f"Connection error: {e}")

st.divider()
st.markdown(
    "<p style='text-align:center'>Don't have an account? "
    "<a href='/register' target='_self'>Register here</a></p>",
    unsafe_allow_html=True,
)
