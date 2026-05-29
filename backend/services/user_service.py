# backend/services/user_service.py
# ─────────────────────────────────────────────
# Business logic layer — keeps routes thin
# All DB operations for users live here
# ─────────────────────────────────────────────
from datetime import datetime, timezone
from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.models.user import User, UserRole
from backend.schemas.user import UserRegister, PasswordChange
from backend.utils.hashing import hash_password, verify_password


class UserService:

    # ── Queries ───────────────────────────────────────────────────
    @staticmethod
    def get_by_id(db: Session, user_id: int) -> Optional[User]:
        return db.get(User, user_id)

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email.lower()).first()

    @staticmethod
    def get_by_username(db: Session, username: str) -> Optional[User]:
        return db.query(User).filter(User.username == username.lower()).first()

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> list[User]:
        return db.query(User).offset(skip).limit(limit).all()

    # ── Registration ──────────────────────────────────────────────
    @staticmethod
    def create_user(db: Session, data: UserRegister, role: UserRole = UserRole.USER) -> User:
        """Create a new user. Raises 409 if email/username already taken."""
        # Pre-check for clearer error messages
        if UserService.get_by_email(db, data.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists",
            )
        if UserService.get_by_username(db, data.username):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This username is already taken",
            )

        user = User(
            email=data.email.lower(),
            username=data.username.lower(),
            full_name=data.full_name,
            hashed_password=hash_password(data.password),
            role=role,
            # For hackathon speed: auto-verify users
            # Set to False and implement email flow for production
            is_verified=True,
        )
        try:
            db.add(user)
            db.commit()
            db.refresh(user)
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Registration failed — email or username conflict",
            )
        return user

    # ── Authentication ────────────────────────────────────────────
    @staticmethod
    def authenticate(db: Session, email: str, password: str) -> User:
        """
        Verify credentials. Returns the User on success.
        Always raises the SAME generic error to prevent user enumeration.
        """
        user = UserService.get_by_email(db, email)
        invalid = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
        if not user:
            # Run hash anyway to prevent timing attacks
            hash_password("dummy-timing-protection")
            raise invalid
        if not verify_password(password, user.hashed_password):
            raise invalid
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your account has been deactivated",
            )
        return user

    # ── Mutations ─────────────────────────────────────────────────
    @staticmethod
    def update_last_login(db: Session, user: User) -> None:
        user.last_login = datetime.now(timezone.utc)
        db.commit()

    @staticmethod
    def change_password(db: Session, user: User, data: PasswordChange) -> None:
        if not verify_password(data.current_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect",
            )
        user.hashed_password = hash_password(data.new_password)
        db.commit()

    @staticmethod
    def deactivate_user(db: Session, user: User) -> None:
        user.is_active = False
        db.commit()

    @staticmethod
    def promote_to_admin(db: Session, user: User) -> User:
        user.role = UserRole.ADMIN
        db.commit()
        db.refresh(user)
        return user
