"""Authentication API routes."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.config.oauth import get_google_client_id
from app.controllers import auth_controller
from app.schemas.user_schema import (
    AuthTokenResponse,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    GoogleAuthRequest,
    MessageResponse,
    RegisterResponse,
    ResetPasswordRequest,
    UserLoginRequest,
    UserRegisterRequest,
    VerifyEmailRequest,
    VerifyResetOtpRequest,
    VerifyResetOtpResponse,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.get("/config")
def auth_config() -> dict:
    cid = get_google_client_id()
    return {"google_enabled": bool(cid), "google_client_id": cid or None, "email_verification_required": True}


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegisterRequest, db: Session = Depends(get_db)) -> RegisterResponse:
    return auth_controller.handle_register(db, payload)


@router.post("/verify-email", response_model=MessageResponse)
def verify_email(payload: VerifyEmailRequest, db: Session = Depends(get_db)) -> MessageResponse:
    return auth_controller.handle_verify_email(db, payload)


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)) -> ForgotPasswordResponse:
    return auth_controller.handle_forgot_password(db, payload)


@router.post("/verify-reset-otp", response_model=VerifyResetOtpResponse)
def verify_reset_otp(payload: VerifyResetOtpRequest, db: Session = Depends(get_db)) -> VerifyResetOtpResponse:
    return auth_controller.handle_verify_reset_otp(db, payload)


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)) -> MessageResponse:
    return auth_controller.handle_reset_password(db, payload)


@router.post("/login", response_model=AuthTokenResponse)
def login(payload: UserLoginRequest, db: Session = Depends(get_db)) -> AuthTokenResponse:
    return auth_controller.handle_login(db, payload)


@router.post("/google", response_model=AuthTokenResponse)
def google_auth(payload: GoogleAuthRequest, db: Session = Depends(get_db)) -> AuthTokenResponse:
    return auth_controller.handle_google_auth(db, payload)
