import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_and_login_and_me(client: AsyncClient) -> None:
    # Register
    register_resp = await client.post(
        "/api/v1/auth/register",
        json={"email": "user@example.com", "password": "secret123"},
    )
    assert register_resp.status_code == 201, register_resp.text
    data = register_resp.json()
    assert data["email"] == "user@example.com"

    # Login
    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "secret123"},
    )
    assert login_resp.status_code == 200, login_resp.text
    token = login_resp.json()["access_token"]

    # Access protected endpoint
    me_resp = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_resp.status_code == 200
    me = me_resp.json()
    assert me["email"] == "user@example.com"
