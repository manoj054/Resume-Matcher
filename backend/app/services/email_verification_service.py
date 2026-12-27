"""Email validation, disposable-domain blocking, DNS check, and SMTP verification."""

from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
import logging
import re
import smtplib
import socket

from app.config.settings import settings
from app.utils.security import generate_secure_token

logger = logging.getLogger(__name__)
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}@(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,24}$")
BLOCKED_DOMAINS = {
    "mailinator.com", "tempmail.com", "temp-mail.org", "10minutemail.com",
    "guerrillamail.com", "yopmail.com", "throwawaymail.com", "trashmail.com",
    "fakeinbox.com", "getnada.com", "dispostable.com", "maildrop.cc",
    "test.com", "fake.com", "invalid", "localhost", "example.com", "example.org", "example.net",
}


def normalize_email(email: str) -> str:
    return (email or "").strip().lower()


def validate_genuine_email(email: str) -> tuple[bool, str]:
    addr = normalize_email(email)
    if not addr or len(addr) > 255 or ".." in addr or not EMAIL_REGEX.match(addr):
        return False, "Invalid email address format. Use a genuine address like name@domain.com."
    domain = addr.rsplit("@", 1)[1]
    if domain in BLOCKED_DOMAINS or any(domain.endswith(f".{d}") for d in BLOCKED_DOMAINS):
        return False, f"Email domain '{domain}' is not allowed. Use a genuine, verifiable email."
    if settings.ENABLE_DNS_EMAIL_CHECK:
        try:
            socket.getaddrinfo(domain, None)
        except socket.gaierror:
            return False, f"Email domain '{domain}' could not be verified."
    return True, ""


def create_verification_token(hours: int = 24) -> tuple[str, datetime]:
    return generate_secure_token(32), datetime.now(timezone.utc) + timedelta(hours=hours)


def _send_email(to_email: str, subject: str, body: str, url: str, token: str, tag: str) -> tuple[bool, str]:
    if settings.SMTP_HOST and settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
        try:
            msg = EmailMessage()
            msg["Subject"] = subject
            msg["From"] = settings.SMTP_FROM_EMAIL
            msg["To"] = to_email
            msg.set_content(body)
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as smtp:
                if settings.SMTP_USE_TLS:
                    smtp.starttls()
                smtp.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
                smtp.send_message(msg)
            return True, url
        except Exception as exc:
            logger.error("%s failed for %s: %s", tag, to_email, exc)
            return False, url
    logger.info("[%s] To: %s | URL: %s | Token: %s", tag, to_email, url, token)
    return False, url


def send_verification_email(to_email: str, full_name: str, token: str) -> tuple[bool, str]:
    url = f"{settings.FRONTEND_URL.rstrip('/')}/login?verify_token={token}"
    body = f"Hello {full_name},\n\nVerify your account: {url}\nToken: {token}\nExpires in 24 hours."
    return _send_email(to_email, f"Verify your email for {settings.APP_NAME}", body, url, token, "DEV EMAIL VERIFICATION")


def generate_otp(digits: int = 6) -> str:
    """Generate a cryptographically random numeric OTP."""
    import secrets
    return "".join(str(secrets.randbelow(10)) for _ in range(digits))


def send_password_reset_email(to_email: str, full_name: str, otp: str) -> tuple[bool, str]:
    body = (
        f"Hello {full_name},\n\n"
        f"Your password reset OTP for {settings.APP_NAME} is: {otp}\n\n"
        "This OTP expires in 10 minutes. If you did not request a password reset, please ignore this email."
    )
    return _send_email(to_email, f"Your {settings.APP_NAME} Password Reset OTP", body, "", otp, "DEV PASSWORD RESET OTP")
