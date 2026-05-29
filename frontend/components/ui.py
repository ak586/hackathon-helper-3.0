# frontend/components/ui.py
# ─────────────────────────────────────────────
# Reusable Streamlit UI components
# ─────────────────────────────────────────────
import streamlit as st
from frontend.utils.session import (
    is_logged_in, get_username, get_user, is_admin,
    clear_session, get_token
)
from frontend.utils.api_client import logout_user


def render_sidebar():
    """
    Persistent sidebar showing auth state + navigation.
    Call this on every page.
    """
    with st.sidebar:
        st.markdown("## 🤖 AI Hackathon")
        st.divider()

        if is_logged_in():
            user = get_user()
            role_badge = "👑 Admin" if is_admin() else "👤 User"

            st.markdown(f"**{get_username()}**")
            st.caption(f"{role_badge} · {user.get('email', '')}")
            st.divider()

            st.markdown("### Navigation")
            st.page_link("app.py",          label="🏠 Home")
            st.page_link("pages/dashboard.py", label="📊 Dashboard")
            st.page_link("pages/ai_chat.py",   label="🤖 AI Chat")
            st.page_link("pages/profile.py",   label="⚙️ Profile")
            if is_admin():
                st.page_link("pages/admin.py", label="🛡️ Admin Panel")

            st.divider()
            if st.button("🚪 Logout", use_container_width=True, type="secondary"):
                try:
                    logout_user(get_token())
                except Exception:
                    pass
                clear_session()
                st.success("Logged out successfully!")
                st.rerun()

        else:
            st.info("Please log in to continue.")
            st.page_link("app.py",            label="🔑 Login")
            st.page_link("pages/register.py", label="📝 Register")


def success_banner(msg: str):
    st.markdown(
        f"""<div style='background:#d4edda;border-left:4px solid #28a745;
        padding:12px 16px;border-radius:6px;color:#155724;margin-bottom:12px'>
        ✅ {msg}</div>""",
        unsafe_allow_html=True,
    )


def error_banner(msg: str):
    st.markdown(
        f"""<div style='background:#f8d7da;border-left:4px solid #dc3545;
        padding:12px 16px;border-radius:6px;color:#721c24;margin-bottom:12px'>
        ❌ {msg}</div>""",
        unsafe_allow_html=True,
    )


def info_banner(msg: str):
    st.markdown(
        f"""<div style='background:#d1ecf1;border-left:4px solid #17a2b8;
        padding:12px 16px;border-radius:6px;color:#0c5460;margin-bottom:12px'>
        ℹ️ {msg}</div>""",
        unsafe_allow_html=True,
    )


def stat_card(label: str, value: str, icon: str = "📌"):
    st.markdown(
        f"""<div style='background:#f8f9fa;border:1px solid #dee2e6;
        border-radius:10px;padding:16px;text-align:center;margin-bottom:8px'>
        <div style='font-size:2rem'>{icon}</div>
        <div style='font-size:1.6rem;font-weight:700;color:#212529'>{value}</div>
        <div style='color:#6c757d;font-size:0.85rem'>{label}</div>
        </div>""",
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str = ""):
    st.markdown(f"# {title}")
    if subtitle:
        st.caption(subtitle)
    st.divider()
