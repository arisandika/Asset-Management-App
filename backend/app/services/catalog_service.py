from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.asset_catalog import AssetCategory, AssetType, AssetUnit
from app.repositories.catalog_repository import CatalogRepository


class CatalogService:
    def __init__(self, db: Session):
        self.repo = CatalogRepository(db)

    def list_categories(self) -> list[AssetCategory]:
        return self.repo.list_categories()

    def list_types(self, category_id: int | None = None) -> list[AssetType]:
        if category_id is not None and self.repo.get_category(category_id) is None:
            raise NotFoundError("Kategori tidak ditemukan")
        return self.repo.list_types(category_id)

    def list_units(self) -> list[AssetUnit]:
        return self.repo.list_units()