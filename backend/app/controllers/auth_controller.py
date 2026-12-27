"""Authentication controller."""

from sqlalchemy.orm import Session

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
from app.services import auth_service


def handle_register(db: Session, payload: UserRegisterRequest) -> RegisterResponse:
    return auth_service.register_user(db, payload)


def handle_login(db: Session, payload: UserLoginRequest) -> AuthTokenResponse:
    return auth_service.login_user(db, payload)


def handle_google_auth(db: Session, payload: GoogleAuthRequest) -> AuthTokenResponse:
    return auth_service.authenticate_with_google(db, payload.id_token)


def handle_verify_email(db: Session, payload: VerifyEmailRequest) -> MessageResponse:
    return auth_service.verify_user_email(db, payload.token)


def handle_forgot_password(db: Session, payload: ForgotPasswordRequest) -> ForgotPasswordResponse:
    return auth_service.request_password_reset(db, payload.email)


def handle_verify_reset_otp(db: Session, payload: VerifyResetOtpRequest) -> VerifyResetOtpResponse:
    return auth_service.verify_password_reset_otp(db, payload.email, payload.otp)


def handle_reset_password(db: Session, payload: ResetPasswordRequest) -> MessageResponse:
    return auth_service.reset_user_password(db, payload.email, payload.reset_session_token, payload.new_password)
