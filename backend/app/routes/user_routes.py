"""Authenticated user profile API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.controllers import user_controller
from app.models.user_model import User
from app.schemas.user_schema import UserResponse, UserUpdateRequest
from app.utils.jwt_handler import get_current_user

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)) -> UserResponse:
    return user_controller.handle_get_profile(current_user)


@router.put("/me", response_model=UserResponse)
def update_me(
    payload: UserUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    return user_controller.handle_update_profile(db, current_user, payload)
