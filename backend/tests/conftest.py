import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, select

from app.core.config import settings
from app.core.database import Base, SessionLocal
from app.main import app
from app.models.user import User
from app.services.catalog_seed import seed_catalog

TEST_EMAIL_SUFFIX = "arisndk36@gmail.com"
TEST_PASSWORD = "password123"


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def new_client():
    """Client baru dengan cookie jar sendiri (simulasi user/browser berbeda)."""
    return TestClient(app)


@pytest.fixture(scope="session", autouse=True)
def seed_reference_data():
    db = SessionLocal()
    try:
        seed_catalog(db)
    finally:
        db.close()


@pytest.fixture(scope="session", autouse=True)
def cleanup_test_users():
    yield
    db = SessionLocal()
    try:
        test_user_ids = select(User.id).where(User.email.like(f"%{TEST_EMAIL_SUFFIX}"))
        # sorted_tables = urutan dependensi; dibalik -> tabel anak dihapus lebih dulu
        for table in reversed(Base.metadata.sorted_tables):
            if table.name != "users" and "user_id" in table.c:
                db.execute(delete(table).where(table.c.user_id.in_(test_user_ids)))
        db.execute(delete(User).where(User.email.like(f"%{TEST_EMAIL_SUFFIX}")))
        db.commit()
    finally:
        db.close()


def unique_email() -> str:
    return f"user_{uuid.uuid4().hex[:12]}{TEST_EMAIL_SUFFIX}"


def csrf_headers(c: TestClient) -> dict:
    return {settings.csrf_header_name: c.cookies.get(settings.csrf_cookie_name, "")}


def register_and_login(c: TestClient, name: str = "Tester") -> str:
    email = unique_email()
    r = c.post("/api/auth/register", json={"name": name, "email": email, "password": TEST_PASSWORD})
    assert r.status_code == 201
    r = c.post("/api/auth/login", json={"email": email, "password": TEST_PASSWORD})
    assert r.status_code == 200
    return email