# frontend/utils/session.py
# ─────────────────────────────────────────────
# Streamlit session state helpers
# Centralises all session logic in one place
# ─────────────────────────────────────────────
import streamlit as st
from typing import Optional


# ── Key constants ─────────────────────────────────────────────────
_TOKEN_KEY = "auth_token"
_REFRESH_KEY = "refresh_token"
_USER_KEY = "current_user"
_LOGGED_IN_KEY = "logged_in"


def init_session():
    """Call once at the top of every page to ensure keys exist."""
    defaults = {
        _TOKEN_KEY: None,
        _REFRESH_KEY: None,
        _USER_KEY: None,
        _LOGGED_IN_KEY: False,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def save_login(access_token: str, refresh_token: Optional[str], user_data: dict):
    """Persist auth state after successful login."""
    st.session_state[_TOKEN_KEY] = access_token
    st.session_state[_REFRESH_KEY] = refresh_token
    st.session_state[_USER_KEY] = user_data
    st.session_state[_LOGGED_IN_KEY] = True


def clear_session():
    """Wipe all auth state (logout)."""
    for key in [_TOKEN_KEY, _REFRESH_KEY, _USER_KEY, _LOGGED_IN_KEY]:
        st.session_state[key] = None if key != _LOGGED_IN_KEY else False


def is_logged_in() -> bool:
    return bool(st.session_state.get(_LOGGED_IN_KEY, False))


def get_token() -> Optional[str]:
    return st.session_state.get(_TOKEN_KEY)


def get_user() -> Optional[dict]:
    return st.session_state.get(_USER_KEY)


def get_username() -> str:
    user = get_user()
    return user.get("username", "User") if user else "User"


def get_user_role() -> str:
    user = get_user()
    return user.get("role", "user") if user else "user"


def is_admin() -> bool:
    return get_user_role() == "admin"


def require_login():
    """
    Call at the top of any protected Streamlit page.
    Redirects to login if not authenticated.
    """
    init_session()
    if not is_logged_in():
        st.warning("🔒 Please log in to access this page.")
        st.stop()
