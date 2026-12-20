from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.common.constants import AssetStatus
from app.models.asset import Asset


class AssetRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, user_id: int, asset_id: int) -> Asset | None:
        return self.db.scalar(
            select(Asset).where(
                Asset.id == asset_id,
                Asset.user_id == user_id,
                Asset.status != AssetStatus.DELETED,
            )
        )

    def list(
        self,
        user_id: int,
        *,
        category_id: int | None,
        asset_type_id: int | None,
        status: str | None,
        search: str | None,
        page: int,
        page_size: int,
    ) -> tuple[list[Asset], int]:
        conditions = [Asset.user_id == user_id, Asset.status != AssetStatus.DELETED]
        if category_id is not None:
            conditions.append(Asset.category_id == category_id)
        if asset_type_id is not None:
            conditions.append(Asset.asset_type_id == asset_type_id)
        if status is not None:
            conditions.append(Asset.status == status)
        if search:
            conditions.append(Asset.name.contains(search.strip(), autoescape=True))

        total = self.db.scalar(select(func.count()).select_from(Asset).where(*conditions)) or 0
        rows = self.db.scalars(
            select(Asset)
            .where(*conditions)
            .order_by(Asset.created_at.desc(), Asset.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(rows), total

    def add(self, asset: Asset) -> Asset:
        self.db.add(asset)
        self.db.flush()
        return asset