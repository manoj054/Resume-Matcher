"""Tests for verified email registration, login protection, and Google OAuth."""

from unittest.mock import MagicMock, patch


def test_rejects_invalid_and_disposable_emails(client):
    bad_emails = [
        "not-an-email",
        "missing@domain",
        "user..name@gmail.com",
        "throwaway@mailinator.com",
        "fake@example.com",
    ]
    for email in bad_emails:
        res = client.post(
            "/api/auth/register",
            json={
                "full_name": "Test User",
                "email": email,
                "password": "StrongPassword123",
            },
        )
        assert res.status_code == 400, f"Expected 400 for {email}, got {res.status_code}"


def test_blocks_login_until_email_verified(client):
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Aarav Patel",
            "email": "aarav.patel@gmail.com",
            "password": "StrongPassword123",
        },
    )
    assert reg.status_code == 201
    assert reg.json()["is_verified"] is False
    verify_token = reg.json()["dev_verification_token"]
    assert verify_token

    # Unverified login must be rejected
    blocked = client.post(
        "/api/auth/login",
        json={"email": "aarav.patel@gmail.com", "password": "StrongPassword123"},
    )
    assert blocked.status_code == 403

    # Verify email and confirm login succeeds
    verify = client.post("/api/auth/verify-email", json={"token": verify_token})
    assert verify.status_code == 200
    assert verify.json()["is_verified"] is True

    login = client.post(
        "/api/auth/login",
        json={"email": "aarav.patel@gmail.com", "password": "StrongPassword123"},
    )
    assert login.status_code == 200
    body = login.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["email"] == "aarav.patel@gmail.com"
    assert body["user"]["is_verified"] is True


def test_google_signin_accepts_verified_and_rejects_unverified(client):
    # Unverified Google account must be rejected
    unverified_resp = MagicMock()
    unverified_resp.status_code = 200
    unverified_resp.json.return_value = {
        "iss": "https://accounts.google.com",
        "aud": "test-google-client-id.apps.googleusercontent.com",
        "sub": "google-uid-111",
        "email": "unverified.user@gmail.com",
        "email_verified": "false",
        "name": "Unverified User",
    }

    with patch("app.services.google_auth_service.httpx.Client") as mock_client:
        mock_client.return_value.__enter__.return_value.get.return_value = unverified_resp
        res = client.post("/api/auth/google", json={"id_token": "x" * 40})
        assert res.status_code == 403

    # Verified Google account succeeds and stores user
    verified_resp = MagicMock()
    verified_resp.status_code = 200
    verified_resp.json.return_value = {
        "iss": "https://accounts.google.com",
        "aud": "test-google-client-id.apps.googleusercontent.com",
        "sub": "google-uid-222",
        "email": "verified.user@gmail.com",
        "email_verified": "true",
        "name": "Verified Google User",
        "picture": "https://example.org/pic.png",
    }

    with patch("app.services.google_auth_service.httpx.Client") as mock_client:
        mock_client.return_value.__enter__.return_value.get.return_value = verified_resp
        res = client.post("/api/auth/google", json={"id_token": "y" * 40})
        assert res.status_code == 200, res.text
        data = res.json()
        assert data["user"]["email"] == "verified.user@gmail.com"
        assert data["user"]["is_verified"] is True
        assert data["user"]["auth_provider"] == "google"


def test_forgot_and_reset_password_flow(client, verified_user_headers):
    # Step 1: Request 6-digit OTP
    req = client.post("/api/auth/forgot-password", json={"email": "priya.sharma@gmail.com"})
    assert req.status_code == 200, req.text
    otp = req.json()["dev_otp"]
    assert otp and len(otp) == 6 and otp.isdigit()

    # Cannot skip OTP verification
    skip = client.post(
        "/api/auth/reset-password",
        json={"email": "priya.sharma@gmail.com", "reset_session_token": "x" * 32, "new_password": "NewPassword456"},
    )
    assert skip.status_code == 400

    # Wrong OTP fails
    bad = client.post(
        "/api/auth/verify-reset-otp",
        json={"email": "priya.sharma@gmail.com", "otp": "000000" if otp != "000000" else "999999"},
    )
    assert bad.status_code == 400

    # Step 2: Confirm OTP -> receive reset session token
    verified = client.post(
        "/api/auth/verify-reset-otp",
        json={"email": "priya.sharma@gmail.com", "otp": otp},
    )
    assert verified.status_code == 200, verified.text
    session_token = verified.json()["reset_session_token"]
    assert verified.json()["verified"] is True

    # Step 3: Change password using verified reset session
    ok = client.post(
        "/api/auth/reset-password",
        json={"email": "priya.sharma@gmail.com", "reset_session_token": session_token, "new_password": "NewPassword456"},
    )
    assert ok.status_code == 200, ok.text

    # Old password fails, new password succeeds
    old_login = client.post(
        "/api/auth/login",
        json={"email": "priya.sharma@gmail.com", "password": "StrongPassword123"},
    )
    assert old_login.status_code == 401

    new_login = client.post(
        "/api/auth/login",
        json={"email": "priya.sharma@gmail.com", "password": "NewPassword456"},
    )
    assert new_login.status_code == 200
    assert new_login.json()["token_type"] == "bearer"
