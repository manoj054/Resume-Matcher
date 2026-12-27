"""Google OAuth 2.0 configuration."""

from app.config.settings import settings

GOOGLE_TOKEN_INFO_URL = "https://oauth2.googleapis.com/tokeninfo"


def get_google_client_id() -> str:
    cid = settings.GOOGLE_CLIENT_ID.strip()
    return "" if not cid or "your-google-client-id" in cid else cid
