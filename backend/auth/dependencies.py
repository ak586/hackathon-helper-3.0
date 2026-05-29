# backend/auth/dependencies.py
# ─────────────────────────────────────────────
# Reusable FastAPI dependencies for auth
# Inject these into any protected route
# ─────────────────────────────────────────────
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.models.user import User, UserRole
from backend.auth.jwt_handler import decode_token
from backend.schemas.user import TokenData

# Extracts "Bearer <token>" from the Authorization header
bearer_scheme = HTTPBearer()


def get_token_data(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> TokenData:
    """Decode the JWT and return its payload — raises 401 if invalid."""
    return decode_token(credentials.credentials)


def get_current_user(
    token_data: TokenData = Depends(get_token_data),
    db: Session = Depends(get_db),
) -> User:
    """
    Resolve TokenData → actual User DB row.
    Use this dependency on any protected endpoint.

    Example:
        @router.get("/me")
        def get_me(user: User = Depends(get_current_user)):
            ...
    """
    user = db.get(User, token_data.user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated")
    return user


def get_current_active_user(user: User = Depends(get_current_user)) -> User:
    """Alias — same as get_current_user but more descriptive name."""
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    """
    Restrict endpoint to admins only.

    Example:
        @router.delete("/users/{id}")
        def delete_user(user: User = Depends(require_admin)):
            ...
    """
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return user


def require_verified(user: User = Depends(get_current_user)) -> User:
    """Restrict to verified email users (hook for future email verification)."""
    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email first",
        )
    return user
