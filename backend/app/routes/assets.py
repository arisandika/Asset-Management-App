import math

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.common.responses import success_response
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.asset import (
    AssetCreateRequest,
    AssetIdRequest,
    AssetListRequest,
    AssetResponse,
    AssetUpdateRequest,
)
from app.services.asset_service import AssetService

router = APIRouter(prefix="/api/assets", tags=["assets"])


def _dump(asset) -> dict:
    return AssetResponse.from_model(asset).model_dump(mode="json")


@router.post("/list")
def list_assets(
    payload: AssetListRequest | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    req = payload or AssetListRequest()
    rows, total = AssetService(db).list_assets(user.id, req)
    return success_response(
        {
            "items": [_dump(a) for a in rows],
            "page": req.page,
            "page_size": req.page_size,
            "total": total,
            "total_pages": math.ceil(total / req.page_size) if total else 0,
        }
    )


@router.post("/detail")
def asset_detail(
    payload: AssetIdRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return success_response(_dump(AssetService(db).get_asset(user.id, payload.id)))


@router.post("/create", status_code=201)
def create_asset(
    payload: AssetCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    asset = AssetService(db).create(user.id, payload)
    return success_response(_dump(asset), "Aset berhasil dibuat")


@router.post("/update")
def update_asset(
    payload: AssetUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    asset = AssetService(db).update(user.id, payload)
    return success_response(_dump(asset), "Aset berhasil diperbarui")


@router.post("/delete")
def delete_asset(
    payload: AssetIdRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    AssetService(db).delete(user.id, payload.id)
    return success_response(None, "Aset berhasil dihapus")