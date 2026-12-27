"""Authentication and user profile schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class UserLoginRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)


class UserRegisterRequest(UserLoginRequest):
    full_name: str = Field(..., min_length=2, max_length=120)
    password: str = Field(..., min_length=8, max_length=128)


class GoogleAuthRequest(BaseModel):
    id_token: str = Field(..., min_length=20)


class VerifyEmailRequest(BaseModel):
    token: str = Field(..., min_length=10, max_length=255)


class ForgotPasswordRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)


class VerifyResetOtpRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    otp: str = Field(..., pattern=r"^\d{6}$")


class VerifyResetOtpResponse(BaseModel):
    message: str
    verified: bool = True
    reset_session_token: str


class ResetPasswordRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    reset_session_token: str = Field(..., min_length=16, max_length=255)
    new_password: str = Field(..., min_length=8, max_length=128)


class ForgotPasswordResponse(BaseModel):
    message: str
    email_sent: bool = False
    dev_otp: Optional[str] = None


class UserUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=120)
    avatar_url: Optional[str] = Field(None, max_length=500)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    auth_provider: str
    avatar_url: Optional[str] = None
    is_verified: bool
    is_active: bool
    role: str
    verified_at: Optional[datetime] = None
    last_login_at: Optional[datetime] = None
    created_at: datetime


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    user: UserResponse


class RegisterResponse(BaseModel):
    message: str
    email: str
    is_verified: bool
    verification_required: bool = True
    dev_verification_token: Optional[str] = None
    dev_verification_url: Optional[str] = None


class MessageResponse(BaseModel):
    message: str
    is_verified: Optional[bool] = None
