from sqlalchemy import select

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.security import hash_token
from app.models.session import UserSession
from tests.conftest import TEST_PASSWORD, csrf_headers, register_and_login, unique_email


# ---------------------------------------------------------------- register
def test_register_success_and_no_password_leak(new_client):
    email = unique_email()
    r = new_client.post(
        "/api/auth/register",
        json={"name": "  Budi  ", "email": email.upper(), "password": TEST_PASSWORD},
    )
    assert r.status_code == 201
    data = r.json()["data"]
    assert data["email"] == email  # dinormalisasi ke lowercase
    assert data["name"] == "Budi"
    assert "password" not in r.text and "password_hash" not in r.text


def test_register_duplicate_email(new_client):
    email = unique_email()
    body = {"name": "A", "email": email, "password": TEST_PASSWORD}
    assert new_client.post("/api/auth/register", json=body).status_code == 201
    r = new_client.post("/api/auth/register", json=body)
    assert r.status_code == 409
    assert r.json()["success"] is False


def test_register_weak_password(new_client):
    r = new_client.post(
        "/api/auth/register",
        json={"name": "A", "email": unique_email(), "password": "pendek"},
    )
    assert r.status_code == 422
    assert r.json()["errors"]


def test_register_invalid_email(new_client):
    r = new_client.post(
        "/api/auth/register",
        json={"name": "A", "email": "bukan-email", "password": TEST_PASSWORD},
    )
    assert r.status_code == 422


def test_validation_error_does_not_echo_password(new_client):
    r = new_client.post(
        "/api/auth/register",
        json={"name": "A", "email": "bukan-email", "password": TEST_PASSWORD},
    )
    assert TEST_PASSWORD not in r.text


# ---------------------------------------------------------------- login
def test_login_sets_secure_cookies(new_client):
    register_and_login(new_client)
    assert new_client.cookies.get(settings.session_cookie_name)
    assert new_client.cookies.get(settings.csrf_cookie_name)


def test_login_wrong_password_and_unknown_email_same_message(new_client):
    email = unique_email()
    new_client.post(
        "/api/auth/register", json={"name": "A", "email": email, "password": TEST_PASSWORD}
    )
    r1 = new_client.post("/api/auth/login", json={"email": email, "password": "SalahBanget999"})
    r2 = new_client.post(
        "/api/auth/login", json={"email": unique_email(), "password": "SalahBanget999"}
    )
    assert r1.status_code == r2.status_code == 401
    assert r1.json()["message"] == r2.json()["message"]


def test_session_token_stored_as_hash_only(new_client):
    register_and_login(new_client)
    token = new_client.cookies.get(settings.session_cookie_name)
    db = SessionLocal()
    try:
        row = db.scalar(select(UserSession).where(UserSession.token_hash == hash_token(token)))
        assert row is not None
        assert db.scalar(select(UserSession).where(UserSession.token_hash == token)) is None
    finally:
        db.close()


# ---------------------------------------------------------------- me / session
def test_me_requires_login(new_client):
    r = new_client.post("/api/auth/me")
    assert r.status_code == 401


def test_me_requires_csrf(new_client):
    register_and_login(new_client)
    r = new_client.post("/api/auth/me")  # tanpa header CSRF
    assert r.status_code == 403


def test_me_success(new_client):
    email = register_and_login(new_client)
    r = new_client.post("/api/auth/me", headers=csrf_headers(new_client))
    assert r.status_code == 200
    assert r.json()["data"]["email"] == email


def test_csrf_wrong_value_rejected(new_client):
    register_and_login(new_client)
    r = new_client.post("/api/auth/me", headers={settings.csrf_header_name: "salah"})
    assert r.status_code == 403


def test_fake_session_token_rejected(new_client):
    new_client.cookies.set(settings.session_cookie_name, "token-palsu")
    new_client.cookies.set(settings.csrf_cookie_name, "x")
    r = new_client.post("/api/auth/me", headers={settings.csrf_header_name: "x"})
    assert r.status_code == 401


# ---------------------------------------------------------------- logout
def test_logout_revokes_session(new_client):
    register_and_login(new_client)
    token = new_client.cookies.get(settings.session_cookie_name)
    headers = csrf_headers(new_client)

    assert new_client.post("/api/auth/logout", headers=headers).status_code == 200

    # Pakai ulang token lama secara manual -> harus ditolak
    new_client.cookies.set(settings.session_cookie_name, token)
    new_client.cookies.set(settings.csrf_cookie_name, headers[settings.csrf_header_name])
    r = new_client.post("/api/auth/me", headers=headers)
    assert r.status_code == 401


def test_logout_requires_csrf(new_client):
    register_and_login(new_client)
    assert new_client.post("/api/auth/logout").status_code == 403


# ---------------------------------------------------------------- isolation
def test_two_users_see_only_themselves(new_client):
    from fastapi.testclient import TestClient

    from app.main import app

    other = TestClient(app)
    email_a = register_and_login(new_client, "A")
    email_b = register_and_login(other, "B")

    ra = new_client.post("/api/auth/me", headers=csrf_headers(new_client))
    rb = other.post("/api/auth/me", headers=csrf_headers(other))
    assert ra.json()["data"]["email"] == email_a
    assert rb.json()["data"]["email"] == email_b
    assert ra.json()["data"]["id"] != rb.json()["data"]["id"]