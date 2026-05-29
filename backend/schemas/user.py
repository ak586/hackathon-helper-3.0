# backend/schemas/user.py
# ─────────────────────────────────────────────
# Pydantic v2 schemas — request validation + response serialisation
# ─────────────────────────────────────────────
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator
from backend.models.user import UserRole


# ── Registration ──────────────────────────────────────────────────
class UserRegister(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_]+$")
    full_name: Optional[str] = Field(None, max_length=200)
    password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v, info):
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("Passwords do not match")
        return v

    @field_validator("password")
    @classmethod
    def password_strength(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


# ── Login ─────────────────────────────────────────────────────────
class UserLogin(BaseModel):
    email: EmailStr
    password: str
    remember_me: bool = False


# ── Token responses ───────────────────────────────────────────────
class Token(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: int            # seconds


class TokenData(BaseModel):
    """Decoded JWT payload — used inside dependencies."""
    user_id: Optional[int] = None
    email: Optional[str] = None
    role: Optional[str] = None


# ── User responses (never expose hashed_password) ─────────────────
class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str]
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login: Optional[datetime]

    model_config = {"from_attributes": True}   # replaces orm_mode in v2


class UserPublic(BaseModel):
    """Minimal public profile — safe to share."""
    id: int
    username: str
    full_name: Optional[str]
    role: UserRole

    model_config = {"from_attributes": True}


# ── Password change ───────────────────────────────────────────────
class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8)
    confirm_new_password: str

    @field_validator("confirm_new_password")
    @classmethod
    def passwords_match(cls, v, info):
        if "new_password" in info.data and v != info.data["new_password"]:
            raise ValueError("New passwords do not match")
        return v


# ── Generic message response ──────────────────────────────────────
class MessageResponse(BaseModel):
    message: str
    success: bool = True
