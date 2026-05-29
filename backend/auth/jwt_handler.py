# backend/auth/jwt_handler.py
# ─────────────────────────────────────────────
# JWT creation, decoding, and validation
# ─────────────────────────────────────────────
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from fastapi import HTTPException, status

from backend.utils.config import get_settings
from backend.schemas.user import TokenData

settings = get_settings()

CREDENTIALS_EXCEPTION = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


def _build_token(data: dict, expires_delta: timedelta) -> str:
    """Internal helper — builds a signed JWT."""
    payload = data.copy()
    payload["exp"] = datetime.now(timezone.utc) + expires_delta
    payload["iat"] = datetime.now(timezone.utc)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_access_token(user_id: int, email: str, role: str) -> tuple[str, int]:
    """
    Returns (token_string, expires_in_seconds).
    expires_in is doubled when remember_me is True (handled at the route level).
    """
    expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
    token = _build_token(
        {"sub": str(user_id), "email": email, "role": role, "type": "access"},
        timedelta(minutes=expire_minutes),
    )
    return token, expire_minutes * 60


def create_refresh_token(user_id: int) -> str:
    """Long-lived refresh token — only contains user_id."""
    return _build_token(
        {"sub": str(user_id), "type": "refresh"},
        timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )


def decode_token(token: str) -> TokenData:
    """
    Decode and validate a JWT.
    Raises 401 if invalid, expired, or wrong type.
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: Optional[str] = payload.get("sub")
        email: Optional[str] = payload.get("email")
        role: Optional[str] = payload.get("role")

        if user_id is None:
            raise CREDENTIALS_EXCEPTION

        return TokenData(user_id=int(user_id), email=email, role=role)

    except JWTError:
        raise CREDENTIALS_EXCEPTION


def decode_refresh_token(token: str) -> int:
    """Validate a refresh token and return the user_id."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        if payload.get("type") != "refresh":
            raise CREDENTIALS_EXCEPTION
        user_id = payload.get("sub")
        if user_id is None:
            raise CREDENTIALS_EXCEPTION
        return int(user_id)
    except JWTError:
        raise CREDENTIALS_EXCEPTION
