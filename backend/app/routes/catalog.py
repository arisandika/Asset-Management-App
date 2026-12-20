from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.common.responses import success_response
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.catalog import (
    AssetTypeResponse,
    CategoryResponse,
    TypeListRequest,
    UnitResponse,
)
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/api/catalog", tags=["catalog"])


def _dump(schema, rows) -> list[dict]:
    return [schema.model_validate(r).model_dump(mode="json") for r in rows]


@router.post("/categories/list")
def list_categories(
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return success_response(_dump(CategoryResponse, CatalogService(db).list_categories()))


@router.post("/types/list")
def list_types(
    payload: TypeListRequest | None = None,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    category_id = payload.category_id if payload else None
    return success_response(_dump(AssetTypeResponse, CatalogService(db).list_types(category_id)))


@router.post("/units/list")
def list_units(
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return success_response(_dump(UnitResponse, CatalogService(db).list_units()))