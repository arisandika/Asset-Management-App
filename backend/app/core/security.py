"""
Password hashing (Argon2id), opaque session token, cookie helper, dan CSRF helper.
"""

import hashlib
import hmac
import re
import secrets
from datetime import datetime, timedelta, timezone

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import Response

from app.core.config import settings

# ------------------------------------------------------------------ password
# Parameter mengikuti rekomendasi RFC 9106 (profil memori rendah)
_hasher = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=4)

MIN_PASSWORD_LENGTH = 10
MAX_PASSWORD_LENGTH = 128

# Hash palsu untuk menyamakan waktu respons saat email tidak ditemukan
_DUMMY_HASH = _hasher.hash("dummy-password-for-timing-equalization")


def validate_password_policy(password: str) -> list[str]:
    """Mengembalikan daftar pelanggaran. List kosong berarti password valid."""
    errors: list[str] = []
    if len(password) < MIN_PASSWORD_LENGTH:
        errors.append(f"Password minimal {MIN_PASSWORD_LENGTH} karakter")
    if len(password) > MAX_PASSWORD_LENGTH:
        errors.append(f"Password maksimal {MAX_PASSWORD_LENGTH} karakter")
    if not re.search(r"[A-Za-z]", password):
        errors.append("Password harus mengandung huruf")
    if not re.search(r"\d", password):
        errors.append("Password harus mengandung angka")
    return errors


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str | None) -> bool:
    """
    Selalu melakukan satu verifikasi Argon2, juga saat user tidak ada
    (password_hash None), supaya waktu respons tidak membocorkan
    apakah email terdaftar.
    """
    if password_hash is None:
        try:
            _hasher.verify(_DUMMY_HASH, password)
        except Exception:
            pass
        return False
    try:
        return _hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def password_needs_rehash(password_hash: str) -> bool:
    return _hasher.check_needs_rehash(password_hash)


# ------------------------------------------------------------------ session
def hash_token(token: str) -> str:
    """SHA-256 hex (64 karakter) -> kolom user_sessions.token_hash."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_session_token() -> tuple[str, str]:
    """Return (token_asli_untuk_cookie, token_hash_untuk_database)."""
    token = secrets.token_urlsafe(32)  # 256-bit random
    return token, hash_token(token)


def session_expires_at() -> datetime:
    """UTC naive, sesuai konvensi kolom DATETIME(6) di database."""
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    return now + timedelta(hours=settings.session_ttl_hours)


# ------------------------------------------------------------------ cookies
def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=settings.session_cookie_name,
        value=token,
        max_age=settings.session_ttl_hours * 3600,
        httponly=True,  # tidak bisa dibaca JavaScript
        secure=settings.session_cookie_secure,
        samesite=settings.session_cookie_samesite,
        path="/",
    )


def set_csrf_cookie(response: Response, csrf_token: str) -> None:
    response.set_cookie(
        key=settings.csrf_cookie_name,
        value=csrf_token,
        max_age=settings.session_ttl_hours * 3600,
        httponly=False,  # harus dibaca frontend untuk dikirim lewat header
        secure=settings.session_cookie_secure,
        samesite=settings.session_cookie_samesite,
        path="/",
    )


def clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(settings.session_cookie_name, path="/")
    response.delete_cookie(settings.csrf_cookie_name, path="/")


# ------------------------------------------------------------------ CSRF
def generate_csrf_token() -> str:
    return secrets.token_urlsafe(32)


def csrf_tokens_match(cookie_value: str | None, header_value: str | None) -> bool:
    """Double-submit cookie: nilai cookie harus sama dengan nilai header."""
    if not cookie_value or not header_value:
        return False
    return hmac.compare_digest(cookie_value.encode(), header_value.encode())