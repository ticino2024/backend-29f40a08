import pytest


@pytest.mark.asyncio
async def test_register_and_login_flow(client):
    payload = {
        "email": "user@example.com",
        "full_name": "Example User",
        "password": "Password123!",
    }

    register_resp = await client.post("/api/v1/auth/register", json=payload)
    assert register_resp.status_code == 201
    data = register_resp.json()
    assert data["email"] == payload["email"].lower()

    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    assert login_resp.status_code == 200
    tokens = login_resp.json()
    assert "access_token" in tokens
    assert tokens["token_type"] == "bearer"
