# frontend/pages/register.py
import streamlit as st

st.set_page_config(page_title="Register · AI Hackathon", page_icon="📝", layout="centered")

from frontend.utils.session import init_session, is_logged_in
from frontend.utils.api_client import register_user
from frontend.components.ui import render_sidebar, error_banner, success_banner

init_session()
render_sidebar()

if is_logged_in():
    st.info("You already have an account.")
    st.page_link("pages/dashboard.py", label="→ Dashboard")
    st.stop()

st.markdown(
    """
    <div style='text-align:center;padding:2rem 0 1rem'>
        <div style='font-size:3rem'>📝</div>
        <h1 style='margin:0'>Create Account</h1>
        <p style='color:#6c757d'>Join the hackathon platform</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("register_form"):
    col1, col2 = st.columns(2)
    with col1:
        username = st.text_input("👤 Username*", placeholder="john_doe")
    with col2:
        full_name = st.text_input("📛 Full Name", placeholder="John Doe")

    email = st.text_input("📧 Email*", placeholder="john@example.com")

    col3, col4 = st.columns(2)
    with col3:
        password = st.text_input("🔑 Password*", type="password", placeholder="Min 8 chars")
    with col4:
        confirm = st.text_input("🔑 Confirm Password*", type="password", placeholder="Repeat password")

    st.caption("* Required · Password must be ≥8 chars with uppercase + digit")
    submitted = st.form_submit_button("Create Account", use_container_width=True, type="primary")

if submitted:
    # Client-side validation
    errors = []
    if not username:  errors.append("Username is required")
    if not email:     errors.append("Email is required")
    if not password:  errors.append("Password is required")
    if password != confirm: errors.append("Passwords do not match")

    if errors:
        error_banner(" · ".join(errors))
    else:
        with st.spinner("Creating your account..."):
            try:
                user = register_user(email, username, full_name, password, confirm)
                success_banner(f"Account created! Welcome, {user['username']} 🎉")
                st.info("You can now log in.")
                st.page_link("app.py", label="→ Go to Login")
            except ValueError as e:
                error_banner(str(e))
            except Exception as e:
                error_banner(f"Connection error: {e}")

st.divider()
st.markdown(
    "<p style='text-align:center'>Already have an account? "
    "<a href='/' target='_self'>Sign in</a></p>",
    unsafe_allow_html=True,
)
