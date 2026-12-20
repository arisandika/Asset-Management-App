import pytest
from fastapi import Response

from app.core import security
from app.core.config import settings


# ---------------- password
def test_hash_is_argon2id_and_verifiable():
    h = security.hash_password("RahasiaKu12345")
    assert h.startswith("$argon2id$")
    assert "RahasiaKu12345" not in h
    assert security.verify_password("RahasiaKu12345", h) is True


def test_wrong_password_rejected():
    h = security.hash_password("RahasiaKu12345")
    assert security.verify_password("SalahBanget999", h) is False


def test_same_password_different_hash():
    assert security.hash_password("RahasiaKu12345") != security.hash_password("RahasiaKu12345")


def test_verify_with_missing_user_returns_false():
    assert security.verify_password("apapun12345", None) is False


def test_verify_with_garbage_hash_returns_false():
    assert security.verify_password("RahasiaKu12345", "bukan-hash-valid") is False


def test_password_policy():
    assert security.validate_password_policy("RahasiaKu12345") == []
    assert security.validate_password_policy("pendek1")
    assert security.validate_password_policy("hanyahurufsaja")
    assert security.validate_password_policy("1234567890123")
    assert security.validate_password_policy("a1" * 100)


# ---------------- session token
def test_session_token_and_hash():
    token, token_hash = security.generate_session_token()
    assert len(token) >= 43
    assert len(token_hash) == 64
    assert token not in token_hash
    assert security.hash_token(token) == token_hash


def test_session_tokens_unique():
    assert security.generate_session_token()[0] != security.generate_session_token()[0]


# ---------------- cookies
def _cookie_headers(response: Response) -> list[str]:
    return [h.lower() for h in response.headers.getlist("set-cookie")]


def test_session_cookie_flags():
    r = Response()
    security.set_session_cookie(r, "tokenabc")
    header = _cookie_headers(r)[0]
    assert header.startswith(f"{settings.session_cookie_name}=tokenabc")
    assert "httponly" in header
    assert "samesite=lax" in header
    assert "path=/" in header


def test_session_cookie_secure_flag(monkeypatch):
    monkeypatch.setattr(settings, "session_cookie_secure", True)
    r = Response()
    security.set_session_cookie(r, "tokenabc")
    assert "secure" in _cookie_headers(r)[0]


def test_csrf_cookie_readable_by_js():
    r = Response()
    security.set_csrf_cookie(r, "csrfabc")
    assert "httponly" not in _cookie_headers(r)[0]


def test_clear_cookies():
    r = Response()
    security.clear_auth_cookies(r)
    headers = _cookie_headers(r)
    assert len(headers) == 2
    assert all("max-age=0" in h for h in headers)


# ---------------- CSRF
def test_csrf_match():
    t = security.generate_csrf_token()
    assert security.csrf_tokens_match(t, t) is True
    assert security.csrf_tokens_match(t, "lain") is False
    assert security.csrf_tokens_match(None, t) is False
    assert security.csrf_tokens_match(t, None) is False
    assert security.csrf_tokens_match("", "") is False