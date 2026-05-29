# frontend/utils/api_client.py
# ─────────────────────────────────────────────
# HTTP client wrapper for all backend API calls
# ─────────────────────────────────────────────
import httpx
import streamlit as st
from typing import Optional

import os
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
TIMEOUT = 10.0


def _headers(token: Optional[str] = None) -> dict:
    h = {"Content-Type": "application/json"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def _handle_response(response: httpx.Response) -> dict:
    """Raise a clean exception on API errors."""
    try:
        data = response.json()
    except Exception:
        data = {"detail": "Unexpected server response"}

    if response.status_code >= 400:
        # Extract readable error message
        detail = data.get("detail", "An error occurred")
        if isinstance(detail, list):
            # Pydantic validation errors
            msgs = [f"{e.get('field','')}: {e.get('message','')}" for e in detail]
            raise ValueError("\n".join(msgs))
        raise ValueError(str(detail))

    return data


# ── Auth API calls ────────────────────────────────────────────────
def register_user(email: str, username: str, full_name: str, password: str, confirm: str) -> dict:
    payload = {
        "email": email,
        "username": username,
        "full_name": full_name or None,
        "password": password,
        "confirm_password": confirm,
    }
    r = httpx.post(f"{BACKEND_URL}/auth/register", json=payload, timeout=TIMEOUT)
    return _handle_response(r)


def login_user(email: str, password: str, remember_me: bool = False) -> dict:
    payload = {"email": email, "password": password, "remember_me": remember_me}
    r = httpx.post(f"{BACKEND_URL}/auth/login", json=payload, timeout=TIMEOUT)
    return _handle_response(r)


def get_current_user(token: str) -> dict:
    r = httpx.get(f"{BACKEND_URL}/auth/me", headers=_headers(token), timeout=TIMEOUT)
    return _handle_response(r)


def change_password(token: str, current: str, new: str, confirm: str) -> dict:
    payload = {
        "current_password": current,
        "new_password": new,
        "confirm_new_password": confirm,
    }
    r = httpx.post(
        f"{BACKEND_URL}/auth/change-password",
        json=payload,
        headers=_headers(token),
        timeout=TIMEOUT,
    )
    return _handle_response(r)


def logout_user(token: str) -> dict:
    r = httpx.post(f"{BACKEND_URL}/auth/logout", headers=_headers(token), timeout=TIMEOUT)
    return _handle_response(r)


# ── AI API calls ──────────────────────────────────────────────────
def chat_with_ai(token: str, message: str, conversation_id: Optional[str] = None) -> dict:
    payload = {"message": message, "conversation_id": conversation_id}
    r = httpx.post(
        f"{BACKEND_URL}/ai/chat",
        json=payload,
        headers=_headers(token),
        timeout=30.0,   # AI can be slow
    )
    return _handle_response(r)


def check_health() -> bool:
    try:
        r = httpx.get(f"{BACKEND_URL}/health", timeout=3.0)
        return r.status_code == 200
    except Exception:
        return False
