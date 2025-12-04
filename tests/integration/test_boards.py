import pytest
import pytest_asyncio
from uuid import uuid4

from app.core.security import UserRole
from app.db.models.team import Team
from app.schemas.user import UserCreate
from app.services.user_service import UserService


@pytest_asyncio.fixture
async def admin_credentials(session_factory):
    email = f"admin-{uuid4().hex[:6]}@example.com"
    password = "AdminPass123!"
    async with session_factory() as session:
        service = UserService(session)
        await service.create_user(
            UserCreate(email=email, full_name="Admin User", password=password, role=UserRole.ADMIN)
        )
        await session.commit()
    return email, password


@pytest_asyncio.fixture
async def team_id(session_factory):
    async with session_factory() as session:
        team = Team(name=f"Team {uuid4().hex[:4]}", description="Test team")
        session.add(team)
        await session.commit()
        return team.id


@pytest_asyncio.fixture
async def auth_headers(client, admin_credentials):
    email, password = admin_credentials
    response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_create_board_flow(client, auth_headers, team_id):
    payload = {
        "team_id": team_id,
        "name": "Delivery Board",
        "description": "Tracks release work",
        "columns": [
            {"name": "Backlog", "position": 0},
            {"name": "In Progress", "position": 1},
        ],
    }

    response = await client.post("/api/v1/boards", json=payload, headers=auth_headers)
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == payload["name"]
    assert len(body["columns"]) == 2

    list_response = await client.get(f"/api/v1/boards/teams/{team_id}", headers=auth_headers)
    assert list_response.status_code == 200
    data = list_response.json()
    assert data["total"] >= 1
