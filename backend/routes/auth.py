# backend/routes/auth.py
# ─────────────────────────────────────────────
# Authentication endpoints
# POST /auth/register
# POST /auth/login
# POST /auth/refresh
# POST /auth/logout
# GET  /auth/me
# POST /auth/change-password
# ─────────────────────────────────────────────
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.schemas.user import (
    UserRegister, UserLogin, Token, UserResponse, PasswordChange, MessageResponse
)
from backend.services.user_service import UserService
from backend.auth.jwt_handler import (
    create_access_token, create_refresh_token, decode_refresh_token
)
from backend.auth.dependencies import get_current_user
from backend.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def register(data: UserRegister, db: Session = Depends(get_db)):
    """
    Create a new user account.
    - Email must be unique
    - Username must be unique (alphanumeric + underscore)
    - Password min 8 chars, must have uppercase + digit
    """
    user = UserService.create_user(db, data)
    return user


@router.post(
    "/login",
    response_model=Token,
    summary="Login and receive JWT tokens",
)
def login(data: UserLogin, db: Session = Depends(get_db)):
    """
    Authenticate with email + password.
    Returns access_token (short-lived) and refresh_token (long-lived).
    Set `remember_me: true` to get a 7-day refresh token.
    """
    user = UserService.authenticate(db, data.email, data.password)
    UserService.update_last_login(db, user)

    # Double access token lifetime for "remember me"
    from backend.utils.config import get_settings
    settings = get_settings()
    expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
    if data.remember_me:
        expire_minutes *= 2

    from datetime import timedelta
    from backend.auth.jwt_handler import _build_token
    access_token = _build_token(
        {"sub": str(user.id), "email": user.email, "role": user.role.value, "type": "access"},
        timedelta(minutes=expire_minutes),
    )

    refresh_token = create_refresh_token(user.id)

    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=expire_minutes * 60,
    )


@router.post(
    "/refresh",
    response_model=Token,
    summary="Get a new access token using refresh token",
)
def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    """Exchange a valid refresh token for a new access token."""
    user_id = decode_refresh_token(refresh_token)
    user = db.get(User, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    access_token, expires_in = create_access_token(user.id, user.email, user.role.value)
    new_refresh = create_refresh_token(user.id)

    return Token(access_token=access_token, refresh_token=new_refresh, expires_in=expires_in)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current authenticated user's profile",
)
def get_me(current_user: User = Depends(get_current_user)):
    """Returns the profile of the currently authenticated user."""
    return current_user


@router.post(
    "/change-password",
    response_model=MessageResponse,
    summary="Change current user's password",
)
def change_password(
    data: PasswordChange,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Change password — requires current password for verification."""
    UserService.change_password(db, current_user, data)
    return MessageResponse(message="Password changed successfully")


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Logout (client-side token invalidation)",
)
def logout(current_user: User = Depends(get_current_user)):
    """
    JWT is stateless — actual invalidation happens on the client
    by deleting the stored token. This endpoint is a clean hook
    for future server-side token blacklisting (Redis etc.).
    """
    return MessageResponse(message=f"Goodbye, {current_user.username}!")
