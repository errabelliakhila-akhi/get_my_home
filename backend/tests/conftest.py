"""Test setup. Tests use their own throwaway database, never the one in .env.

Set TEST_DATABASE_URL to run them against an EMPTY MySQL database instead of SQLite
(all tables in it are dropped).
"""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["DATABASE_URL"] = os.getenv("TEST_DATABASE_URL") or f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ["SECRET_KEY"] = "test-secret-key"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.security import hash_password  # noqa: E402
from app.database import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Role, User  # noqa: E402

API = "/api/v1"


@pytest.fixture
def client():
    """A test client on a fresh, empty database."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app) as test_client:
        yield test_client


def login(client, email: str, password: str = "Secret@123") -> dict:
    response = client.post(f"{API}/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def register(client, email: str) -> dict:
    body = {"full_name": "Test User", "email": email, "phone": "9876543210", "password": "Secret@123"}
    assert client.post(f"{API}/auth/register", json=body).status_code == 201
    return login(client, email)


@pytest.fixture
def user(client):
    return register(client, "user@example.com")


@pytest.fixture
def other(client):
    return register(client, "other@example.com")


@pytest.fixture
def admin(client):
    with SessionLocal() as db:
        db.add(User(
            full_name="Admin", email="admin@example.com", phone="9000000000",
            role=Role.ADMIN, hashed_password=hash_password("Secret@123"),
        ))
        db.commit()
    return login(client, "admin@example.com")


@pytest.fixture
def master(client, admin):
    """One city and one property type."""
    city = client.post(f"{API}/cities", json={"name": "Pune", "state": "Maharashtra"}, headers=admin).json()
    kind = client.post(f"{API}/property-types", json={"name": "Villa"}, headers=admin).json()
    return {"city_id": city["id"], "property_type_id": kind["id"]}


def listing(master, **changes) -> dict:
    return {
        "title": "Lovely family home", "description": "Nice place", "listing_type": "RENT",
        "price": 20000, "bedrooms": 2, "area_sqft": 1000, "furnishing": "FURNISHED",
        "locality": "Baner", **master, **changes,
    }
