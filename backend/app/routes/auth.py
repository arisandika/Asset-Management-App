from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.common.responses import success_response
from app.core.database import get_db
from app.core.dependencies import AuthContext, get_auth_context, get_current_user
from app.core.security import clear_auth_cookies, set_csrf_cookie, set_session_cookie
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _user_data(user: User) -> dict:
    return UserResponse.model_validate(user).model_dump(mode="json")


@router.post("/register", status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    user = AuthService(db).register(payload.name, payload.email, payload.password)
    return success_response(_user_data(user), "Registrasi berhasil")


@router.post("/login")
def login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user, token, csrf = AuthService(db).login(payload.email, payload.password)
    set_session_cookie(response, token)
    set_csrf_cookie(response, csrf)
    return success_response(_user_data(user), "Login berhasil")


@router.post("/logout")
def logout(
    response: Response,
    ctx: AuthContext = Depends(get_auth_context),
    db: Session = Depends(get_db),
):
    AuthService(db).logout(ctx.session)
    clear_auth_cookies(response)
    return success_response(None, "Logout berhasil")


@router.post("/me")
def me(user: User = Depends(get_current_user)):
    return success_response(_user_data(user))