from __future__ import annotations


async def test_login_and_me(client):
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@ranpulse.dev", "password": "Admin123!"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["user"]["role"] == "admin"

    me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {payload['access_token']}"})
    assert me.status_code == 200
    assert me.json()["email"] == "admin@ranpulse.dev"
