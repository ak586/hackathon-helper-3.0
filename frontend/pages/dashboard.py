# frontend/pages/dashboard.py
import streamlit as st
from datetime import datetime

st.set_page_config(page_title="Dashboard · AI Hackathon", page_icon="📊", layout="wide")

from frontend.utils.session import require_login, get_user, is_admin, get_token
from frontend.utils.api_client import check_health
from frontend.components.ui import render_sidebar, page_header, stat_card

require_login()  # 🔒 redirects to login if not authenticated
render_sidebar()

user = get_user()
page_header(
    f"📊 Dashboard",
    f"Welcome back, {user.get('full_name') or user.get('username')}!",
)

# ── Stat cards ────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
with col1:
    stat_card("Role", user.get("role", "user").title(), "🎭")
with col2:
    stat_card("Status", "Active ✅" if user.get("is_active") else "Inactive", "🔋")
with col3:
    stat_card("Verified", "Yes ✅" if user.get("is_verified") else "No ❌", "✉️")
with col4:
    backend_ok = check_health()
    stat_card("Backend", "Online 🟢" if backend_ok else "Offline 🔴", "🖥️")

st.divider()

# ── Account info ──────────────────────────────────────────────────
col_l, col_r = st.columns([1, 1])

with col_l:
    st.subheader("👤 Account Info")
    st.markdown(f"**Username:** `{user.get('username')}`")
    st.markdown(f"**Email:** `{user.get('email')}`")
    st.markdown(f"**Full Name:** {user.get('full_name') or '—'}")
    st.markdown(f"**Role:** {user.get('role', 'user').title()}")

    joined = user.get("created_at", "")
    if joined:
        try:
            dt = datetime.fromisoformat(joined.replace("Z", "+00:00"))
            joined = dt.strftime("%d %b %Y, %H:%M UTC")
        except Exception:
            pass
    st.markdown(f"**Joined:** {joined}")

with col_r:
    st.subheader("🚀 Quick Actions")
    st.page_link("pages/ai_chat.py",  label="🤖 Open AI Chat")
    st.page_link("pages/profile.py",  label="⚙️ Manage Profile")
    if is_admin():
        st.page_link("pages/admin.py", label="🛡️ Admin Panel")

st.divider()
st.subheader("🔧 Extend This Dashboard")
st.info(
    "This dashboard is your hackathon starting point. "
    "Add charts, AI widgets, file uploaders, or analytics here!"
)

with st.expander("📖 Integration Tips"):
    st.markdown("""
    **Add your AI feature:**
    ```python
    from frontend.utils.api_client import chat_with_ai
    reply = chat_with_ai(get_token(), "Hello AI!")
    ```

    **Add a new backend route:**
    ```python
    # backend/routes/my_feature.py
    @router.post("/my-feature")
    def my_feature(current_user = Depends(get_current_user)):
        ...
    ```

    **Add a new Streamlit page:**
    - Create `frontend/pages/my_page.py`
    - It auto-appears in Streamlit's sidebar nav
    """)
