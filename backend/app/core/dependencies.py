from dataclasses import dataclass

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import csrf_tokens_match
from app.models.session import UserSession
from app.models.user import User
from app.services.auth_service import AuthService


@dataclass
class AuthContext:
    user: User
    session: UserSession


def get_auth_context(request: Request, db: Session = Depends(get_db)) -> AuthContext:
    token = request.cookies.get(settings.session_cookie_name)
    if not token:
        raise UnauthorizedError()

    user, session = AuthService(db).authenticate(token)

    csrf_cookie = request.cookies.get(settings.csrf_cookie_name)
    csrf_header = request.headers.get(settings.csrf_header_name)
    if not csrf_tokens_match(csrf_cookie, csrf_header):
        raise ForbiddenError("CSRF token tidak valid")

    return AuthContext(user=user, session=session)


def get_current_user(ctx: AuthContext = Depends(get_auth_context)) -> User:
    """Dipakai semua route yang butuh login. user.id adalah dasar filter ownership."""
    return ctx.user