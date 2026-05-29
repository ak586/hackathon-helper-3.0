# backend/routes/users.py
# ─────────────────────────────────────────────
# User management routes
# GET  /users/         (admin only)
# GET  /users/{id}     (admin only)
# DELETE /users/{id}   (admin only)
# POST /users/{id}/promote (admin only)
# ─────────────────────────────────────────────
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.schemas.user import UserResponse, UserPublic, MessageResponse
from backend.services.user_service import UserService
from backend.auth.dependencies import get_current_user, require_admin
from backend.models.user import User

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/",
    response_model=list[UserResponse],
    summary="List all users (Admin only)",
)
def list_users(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),          # enforces admin role
):
    return UserService.get_all(db, skip=skip, limit=limit)


@router.get(
    "/{user_id}",
    response_model=UserPublic,
    summary="Get a user by ID",
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),       # any authenticated user
):
    user = UserService.get_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.post(
    "/{user_id}/promote",
    response_model=UserResponse,
    summary="Promote a user to Admin (Admin only)",
)
def promote_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    user = UserService.get_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserService.promote_to_admin(db, user)


@router.delete(
    "/{user_id}",
    response_model=MessageResponse,
    summary="Deactivate a user (Admin only)",
)
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="You cannot deactivate yourself")
    user = UserService.get_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    UserService.deactivate_user(db, user)
    return MessageResponse(message=f"User {user.username} has been deactivated")
