"""Authentication service: registration, email verification, login, and Google OAuth."""

from datetime import datetime, timedelta, timezone
import hashlib
import hmac

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.models.user_model import User
from app.schemas.user_schema import (
    AuthTokenResponse,
    ForgotPasswordResponse,
    MessageResponse,
    RegisterResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
    VerifyResetOtpResponse,
)
from app.services.email_verification_service import (
    create_verification_token,
    generate_otp,
    normalize_email,
    send_password_reset_email,
    send_verification_email,
    validate_genuine_email,
)
from app.services.google_auth_service import verify_google_id_token
from app.utils.jwt_handler import create_access_token
from app.utils.security import hash_password, validate_password_strength, verify_password


def _token_response(user: User) -> AuthTokenResponse:
    return AuthTokenResponse(
        access_token=create_access_token(user.id, user.email),
        expires_in_minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
        user=UserResponse.model_validate(user),
    )


def _require_valid_email(email_raw: str) -> str:
    email = normalize_email(email_raw)
    ok, err = validate_genuine_email(email)
    if not ok:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, err)
    return email


def register_user(db: Session, payload: UserRegisterRequest) -> RegisterResponse:
    email = _require_valid_email(payload.email)
    ok, pwd_err = validate_password_strength(payload.password)
    if not ok:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, pwd_err)
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists.")

    token, expires_at = create_verification_token()
    user = User(
        full_name=payload.full_name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        auth_provider="local",
        verification_token=token,
        verification_token_expires_at=expires_at,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    sent, url = send_verification_email(user.email, user.full_name, token)
    return RegisterResponse(
        message="Registration successful! Please verify your email before signing in." if sent else "Registration successful! Verify your email to activate your account.",
        email=user.email,
        is_verified=False,
        dev_verification_token=token if settings.EXPOSE_DEV_VERIFICATION_TOKEN else None,
        dev_verification_url=url if settings.EXPOSE_DEV_VERIFICATION_TOKEN else None,
    )


def verify_user_email(db: Session, token: str) -> MessageResponse:
    user = db.query(User).filter(User.verification_token == (token or "").strip()).first()
    if not user:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid or already used verification token.")

    now = datetime.now(timezone.utc)
    if user.verification_token_expires_at:
        exp = user.verification_token_expires_at
        if (exp.replace(tzinfo=timezone.utc) if exp.tzinfo is None else exp) < now:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Verification token has expired.")

    user.is_verified = True
    user.verified_at = now
    user.verification_token = None
    user.verification_token_expires_at = None
    db.commit()
    return MessageResponse(message="Email verified successfully. You can now sign in.", is_verified=True)


def login_user(db: Session, payload: UserLoginRequest) -> AuthTokenResponse:
    email = _require_valid_email(payload.email)
    user = db.query(User).filter(User.email == email).first()
    if not user or (user.password_hash and not verify_password(payload.password, user.password_hash)):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password.")
    if not user.password_hash:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "This account uses Google Sign-In.")
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Your account has been deactivated.")
    if not user.is_verified:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Email address is not verified. Verify your email first.")

    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(user)
    return _token_response(user)


def _hash_reset_value(user_id: int, value: str) -> str:
    return hashlib.sha256(f"{settings.SECRET_KEY}:{user_id}:{value}".encode()).hexdigest()


def _check_not_expired(expires_at: datetime | None, msg: str) -> None:
    if expires_at:
        exp = expires_at.replace(tzinfo=timezone.utc) if expires_at.tzinfo is None else expires_at
        if exp < datetime.now(timezone.utc):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, msg)


def request_password_reset(db: Session, email_raw: str) -> ForgotPasswordResponse:
    email = _require_valid_email(email_raw)
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No account found with this email address.")
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This account has been deactivated.")

    otp = generate_otp(6)
    user.reset_token = f"otp:{_hash_reset_value(user.id, otp)}"
    user.reset_token_expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
    db.commit()

    sent, _ = send_password_reset_email(user.email, user.full_name, otp)
    if not sent and not settings.EXPOSE_DEV_VERIFICATION_TOKEN:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Failed to send OTP email. Check SMTP settings in backend/.env.",
        )

    return ForgotPasswordResponse(
        message=(
            f"A 6-digit OTP has been sent to {user.email}. It expires in 10 minutes."
            if sent
            else f"OTP generated for {user.email}. Configure SMTP in backend/.env to deliver real emails."
        ),
        email_sent=sent,
        dev_otp=otp if (not sent and settings.EXPOSE_DEV_VERIFICATION_TOKEN) else None,
    )


def verify_password_reset_otp(db: Session, email_raw: str, otp: str) -> VerifyResetOtpResponse:
    email = _require_valid_email(email_raw)
    user = db.query(User).filter(User.email == email).first()
    if not user or not user.reset_token or not user.reset_token.startswith("otp:"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "No active OTP request found. Please request a new OTP.")

    _check_not_expired(user.reset_token_expires_at, "OTP has expired. Please request a new OTP.")

    expected = f"otp:{_hash_reset_value(user.id, (otp or '').strip())}"
    if not hmac.compare_digest(expected, user.reset_token):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid OTP. Please check and try again.")

    session_token, _ = create_verification_token()
    user.reset_token = f"verified:{_hash_reset_value(user.id, session_token)}"
    user.reset_token_expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
    db.commit()

    return VerifyResetOtpResponse(
        message="OTP verified! Now enter your new password.",
        verified=True,
        reset_session_token=session_token,
    )


def reset_user_password(db: Session, email_raw: str, reset_session_token: str, new_password: str) -> MessageResponse:
    email = _require_valid_email(email_raw)
    ok, pwd_err = validate_password_strength(new_password)
    if not ok:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, pwd_err)

    user = db.query(User).filter(User.email == email).first()
    if not user or not user.reset_token or not user.reset_token.startswith("verified:"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Please verify your OTP before changing your password.")

    _check_not_expired(user.reset_token_expires_at, "Reset session expired. Please request a new OTP.")

    expected = f"verified:{_hash_reset_value(user.id, (reset_session_token or '').strip())}"
    if not hmac.compare_digest(expected, user.reset_token):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid password reset session. Please verify OTP again.")

    user.password_hash = hash_password(new_password)
    user.reset_token = None
    user.reset_token_expires_at = None
    if user.auth_provider == "google":
        user.auth_provider = "google+local"
    db.commit()
    return MessageResponse(message="Password changed successfully. You can now sign in with your new password.")


def authenticate_with_google(db: Session, id_token: str) -> AuthTokenResponse:
    profile = verify_google_id_token(id_token)
    now = datetime.now(timezone.utc)
    user = (
        db.query(User).filter(User.google_id == profile["google_id"]).first()
        or db.query(User).filter(User.email == profile["email"]).first()
    )
    if user:
        user.google_id = profile["google_id"]
        user.is_verified = True
        user.verified_at = user.verified_at or now
        user.avatar_url = profile.get("avatar_url") or user.avatar_url
        if user.auth_provider == "local":
            user.auth_provider = "google+local"
        user.last_login_at = now
    else:
        user = User(
            full_name=profile["full_name"],
            email=profile["email"],
            auth_provider="google",
            google_id=profile["google_id"],
            avatar_url=profile.get("avatar_url"),
            is_verified=True,
            is_active=True,
            verified_at=now,
            last_login_at=now,
        )
        db.add(user)

    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Your account has been deactivated.")
    db.commit()
    db.refresh(user)
    return _token_response(user)
