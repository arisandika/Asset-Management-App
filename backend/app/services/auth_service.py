from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError, UnauthorizedError
from app.core.security import (
    generate_csrf_token,
    generate_session_token,
    hash_password,
    hash_token,
    password_needs_rehash,
    session_expires_at,
    validate_password_policy,
    verify_password,
)
from app.models.session import UserSession
from app.models.user import User
from app.repositories.session_repository import SessionRepository
from app.repositories.user_repository import UserRepository

INVALID_CREDENTIALS = "Email atau password salah"


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)
        self.sessions = SessionRepository(db)

    def register(self, name: str, email: str, password: str) -> User:
        problems = validate_password_policy(password)
        if problems:
            raise BusinessRuleError(
                "Password tidak memenuhi syarat",
                [{"field": "password", "message": m} for m in problems],
            )

        email = email.strip().lower()
        if self.users.get_by_email(email):
            raise ConflictError("Email sudah terdaftar")

        user = User(
            name=name.strip(),
            email=email,
            password_hash=hash_password(password),
            status="ACTIVE",
        )
        try:
            self.users.add(user)
            self.db.commit()
        except IntegrityError:  # race condition: email didaftarkan bersamaan
            self.db.rollback()
            raise ConflictError("Email sudah terdaftar") from None
        return user

    def login(self, email: str, password: str) -> tuple[User, str, str]:
        """Return (user, session_token_untuk_cookie, csrf_token)."""
        user = self.users.get_by_email(email.strip().lower())

        # Selalu verifikasi (juga saat user tidak ada) agar waktu respons seragam
        valid = verify_password(password, user.password_hash if user else None)
        if not valid or user is None or user.status != "ACTIVE":
            raise UnauthorizedError(INVALID_CREDENTIALS)

        if password_needs_rehash(user.password_hash):
            user.password_hash = hash_password(password)

        token, token_hash = generate_session_token()
        self.sessions.add(user.id, token_hash, session_expires_at())
        self.db.commit()
        return user, token, generate_csrf_token()

    def authenticate(self, token: str) -> tuple[User, UserSession]:
        session = self.sessions.get_active_by_token_hash(hash_token(token))
        if session is None:
            raise UnauthorizedError()
        user = self.users.get_by_id(session.user_id)
        if user is None or user.status != "ACTIVE":
            raise UnauthorizedError()
        return user, session

    def logout(self, session: UserSession) -> None:
        self.sessions.revoke(session)
        self.db.commit()