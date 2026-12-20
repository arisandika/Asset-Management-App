from typing import Any


def success_response(data: Any = None, message: str = "Request successful") -> dict:
    return {"success": True, "message": message, "data": data}


def error_response(message: str = "Request failed", errors: list | None = None) -> dict:
    return {"success": False, "message": message, "errors": errors or []}