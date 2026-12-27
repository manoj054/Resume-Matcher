"""Google OAuth 2.0 ID token verification service."""

from fastapi import HTTPException, status
import httpx

from app.config.oauth import GOOGLE_TOKEN_INFO_URL, get_google_client_id
from app.services.email_verification_service import normalize_email, validate_genuine_email


def verify_google_id_token(id_token: str) -> dict:
    client_id = get_google_client_id()
    if not client_id:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Google Sign-In is not configured. Set GOOGLE_CLIENT_ID in backend/.env.",
        )

    try:
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(GOOGLE_TOKEN_INFO_URL, params={"id_token": id_token})
    except httpx.RequestError as exc:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, "Unable to reach Google auth servers.") from exc

    if resp.status_code != 200:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired Google ID token.")

    data = resp.json()
    if data.get("iss") not in {"https://accounts.google.com", "accounts.google.com"}:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid Google token issuer.")
    if data.get("aud") != client_id:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Google token audience mismatch.")
    if str(data.get("email_verified", "")).lower() != "true":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only verified Google emails are allowed.")

    email = normalize_email(data.get("email", ""))
    ok, err = validate_genuine_email(email)
    if not ok:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, err)

    if not data.get("sub"):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Google token missing account ID.")

    return {
        "google_id": str(data["sub"]),
        "email": email,
        "full_name": (data.get("name") or email.split("@")[0]).strip()[:120],
        "avatar_url": data.get("picture"),
    }
