from datetime import datetime
from decimal import Decimal

from sqlalchemy import CHAR, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.asset_catalog import AssetCategory, AssetType, AssetUnit
from app.models.base import (
    TABLE_ARGS,
    created_at_column,
    fk_column,
    pk_column,
    updated_at_column,
)


class Asset(Base):
    __tablename__ = "assets"
    __table_args__ = (TABLE_ARGS,)

    id: Mapped[int] = pk_column()
    user_id: Mapped[int] = fk_column("users.id")
    category_id: Mapped[int] = fk_column("asset_categories.id")
    asset_type_id: Mapped[int] = fk_column("asset_types.id")
    unit_id: Mapped[int | None] = fk_column("asset_units.id", nullable=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(24, 8), default=Decimal("0"), nullable=False)
    currency: Mapped[str] = mapped_column(CHAR(3), default="IDR", nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="ACTIVE", nullable=False)
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()

    # Data katalog kecil -> eager join supaya tidak N+1 saat list
    category: Mapped[AssetCategory] = relationship(lazy="joined")
    asset_type: Mapped[AssetType] = relationship(lazy="joined")
    unit: Mapped[AssetUnit | None] = relationship(lazy="joined")