# frontend/pages/admin.py
import streamlit as st

st.set_page_config(page_title="Admin · AI Hackathon", page_icon="🛡️", layout="wide")

from frontend.utils.session import require_login, is_admin, get_token
from frontend.utils.api_client import BACKEND_URL, _headers
from frontend.components.ui import render_sidebar, page_header, error_banner, success_banner
import httpx

require_login()
render_sidebar()

if not is_admin():
    st.error("🚫 Admin access required.")
    st.stop()

page_header("🛡️ Admin Panel", "Manage users and system settings")

# ── Fetch all users ───────────────────────────────────────────────
try:
    r = httpx.get(
        f"{BACKEND_URL}/users/",
        headers=_headers(get_token()),
        timeout=10,
    )
    if r.status_code == 200:
        users = r.json()
    else:
        users = []
        error_banner(f"Failed to load users: {r.text}")
except Exception as e:
    users = []
    error_banner(f"Connection error: {e}")

st.subheader(f"👥 All Users ({len(users)})")

if users:
    # Build a display table
    import pandas as pd
    df = pd.DataFrame([{
        "ID":       u["id"],
        "Username": u["username"],
        "Email":    u["email"],
        "Role":     u["role"],
        "Active":   "✅" if u["is_active"] else "❌",
        "Verified": "✅" if u["is_verified"] else "❌",
        "Joined":   u["created_at"][:10],
    } for u in users])
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("⚡ User Actions")
    col1, col2 = st.columns(2)
    with col1:
        promote_id = st.number_input("Promote user to Admin (enter user ID)", min_value=1, step=1)
        if st.button("👑 Promote to Admin", type="primary"):
            try:
                r = httpx.post(
                    f"{BACKEND_URL}/users/{int(promote_id)}/promote",
                    headers=_headers(get_token()),
                    timeout=10,
                )
                if r.status_code == 200:
                    success_banner(f"User {int(promote_id)} promoted to Admin!")
                    st.rerun()
                else:
                    error_banner(r.json().get("detail", "Failed"))
            except Exception as e:
                error_banner(str(e))
    with col2:
        deactivate_id = st.number_input("Deactivate user (enter user ID)", min_value=1, step=1)
        if st.button("🚫 Deactivate User", type="secondary"):
            try:
                r = httpx.delete(
                    f"{BACKEND_URL}/users/{int(deactivate_id)}",
                    headers=_headers(get_token()),
                    timeout=10,
                )
                if r.status_code == 200:
                    success_banner(f"User {int(deactivate_id)} deactivated.")
                    st.rerun()
                else:
                    error_banner(r.json().get("detail", "Failed"))
            except Exception as e:
                error_banner(str(e))
else:
    st.info("No users found.")
