import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.common.responses import error_response

logger = logging.getLogger(__name__)


class AppException(Exception):
    status_code: int = 400
    default_message: str = "Request failed"

    def __init__(self, message: str | None = None, errors: list | None = None):
        self.message = message or self.default_message
        self.errors = errors or []
        super().__init__(self.message)


class NotFoundError(AppException):
    status_code = 404
    default_message = "Resource not found"


class UnauthorizedError(AppException):
    status_code = 401
    default_message = "Authentication required"


class ForbiddenError(AppException):
    status_code = 403
    default_message = "Access denied"


class ConflictError(AppException):
    status_code = 409
    default_message = "Conflict"


class BusinessRuleError(AppException):
    status_code = 422
    default_message = "Business rule violation"


class ServiceUnavailableError(AppException):
    status_code = 503
    default_message = "Service unavailable"


class EncryptionError(AppException):
    """Dipakai pada Phase 3. Pesan tidak boleh memuat data sensitif."""

    status_code = 500
    default_message = "Internal error"


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        return JSONResponse(
            status_code=exc.status_code,
            content=error_response(exc.message, exc.errors),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        # Sengaja TIDAK mengembalikan input asli (bisa berisi nominal / base64)
        errors = [
            {"field": ".".join(str(p) for p in err["loc"]), "message": err["msg"]}
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=error_response("Validation error", errors),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content=error_response(str(exc.detail)),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        # Log tipe exception saja, tanpa isi request
        logger.error("Unhandled error on %s: %s", request.url.path, type(exc).__name__)
        return JSONResponse(
            status_code=500,
            content=error_response("Internal server error"),
        )