from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.asset_catalog import AssetCategory, AssetType, AssetUnit


class CatalogRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_categories(self) -> list[AssetCategory]:
        return list(self.db.scalars(select(AssetCategory).order_by(AssetCategory.id)))

    def get_category(self, category_id: int) -> AssetCategory | None:
        return self.db.get(AssetCategory, category_id)

    def list_types(self, category_id: int | None = None) -> list[AssetType]:
        stmt = select(AssetType).order_by(AssetType.id)
        if category_id is not None:
            stmt = stmt.where(AssetType.category_id == category_id)
        return list(self.db.scalars(stmt))

    def list_units(self) -> list[AssetUnit]:
        return list(self.db.scalars(select(AssetUnit).order_by(AssetUnit.id)))