"""Tests for authenticated user profile endpoints."""


def test_profile_requires_authentication(client):
    res = client.get("/api/users/me")
    assert res.status_code == 401


def test_get_and_update_profile(client, verified_user_headers):
    me = client.get("/api/users/me", headers=verified_user_headers)
    assert me.status_code == 200
    assert me.json()["full_name"] == "Priya Sharma"

    updated = client.put(
        "/api/users/me",
        headers=verified_user_headers,
        json={"full_name": "Priya Verma"},
    )
    assert updated.status_code == 200
    assert updated.json()["full_name"] == "Priya Verma"
