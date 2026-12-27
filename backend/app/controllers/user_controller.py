"""User profile controller."""

from sqlalchemy.orm import Session

from app.models.user_model import User
from app.schemas.user_schema import UserResponse, UserUpdateRequest


def handle_get_profile(user: User) -> UserResponse:
    return UserResponse.model_validate(user)


def handle_update_profile(db: Session, user: User, payload: UserUpdateRequest) -> UserResponse:
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.avatar_url is not None:
        user.avatar_url = payload.avatar_url.strip() or None
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)
