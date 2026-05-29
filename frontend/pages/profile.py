# frontend/pages/profile.py
import streamlit as st

st.set_page_config(page_title="Profile · AI Hackathon", page_icon="⚙️", layout="centered")

from frontend.utils.session import require_login, get_user, get_token, get_username
from frontend.utils.api_client import change_password
from frontend.components.ui import render_sidebar, page_header, success_banner, error_banner

require_login()
render_sidebar()

user = get_user()
page_header("⚙️ Profile Settings", f"Manage your account · {get_username()}")

# ── Profile display ───────────────────────────────────────────────
with st.container(border=True):
    st.subheader("Account Details")
    col1, col2 = st.columns(2)
    col1.metric("Username", user.get("username", "—"))
    col2.metric("Role", user.get("role", "user").title())
    st.text_input("Email", value=user.get("email", ""), disabled=True)
    st.text_input("Full Name", value=user.get("full_name") or "", disabled=True)
    st.caption("Contact your admin to update email or full name.")

st.divider()

# ── Change password ───────────────────────────────────────────────
st.subheader("🔑 Change Password")

with st.form("change_password_form"):
    current_pw  = st.text_input("Current Password", type="password")
    new_pw      = st.text_input("New Password", type="password",
                                help="Min 8 chars · must include uppercase + digit")
    confirm_pw  = st.text_input("Confirm New Password", type="password")
    submitted   = st.form_submit_button("Update Password", type="primary")

if submitted:
    if not all([current_pw, new_pw, confirm_pw]):
        error_banner("All password fields are required.")
    elif new_pw != confirm_pw:
        error_banner("New passwords do not match.")
    elif len(new_pw) < 8:
        error_banner("New password must be at least 8 characters.")
    else:
        with st.spinner("Updating password..."):
            try:
                change_password(get_token(), current_pw, new_pw, confirm_pw)
                success_banner("Password updated successfully! Please log in again.")
            except ValueError as e:
                error_banner(str(e))
            except Exception as e:
                error_banner(f"Error: {e}")
