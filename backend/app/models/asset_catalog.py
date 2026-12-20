from datetime import datetime

from sqlalchemy import String, Text
from sqlalchemy.dialects.mysql import TINYINT
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TABLE_ARGS, created_at_column, fk_column, pk_column


class AssetCategory(Base):
    __tablename__ = "asset_categories"
    __table_args__ = (TABLE_ARGS,)

    id: Mapped[int] = pk_column()
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = created_at_column()


class AssetType(Base):
    __tablename__ = "asset_types"
    __table_args__ = (TABLE_ARGS,)

    id: Mapped[int] = pk_column()
    category_id: Mapped[int] = fk_column("asset_categories.id")
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = created_at_column()


class AssetUnit(Base):
    __tablename__ = "asset_units"
    __table_args__ = (TABLE_ARGS,)

    id: Mapped[int] = pk_column()
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    symbol: Mapped[str] = mapped_column(String(20), nullable=False)
    precision: Mapped[int] = mapped_column(TINYINT(unsigned=True), default=8, nullable=False)
    created_at: Mapped[datetime] = created_at_column()