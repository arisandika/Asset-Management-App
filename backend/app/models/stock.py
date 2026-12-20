from datetime import datetime
from decimal import Decimal

from sqlalchemy import CHAR, Numeric, String
from sqlalchemy.dialects.mysql import DATETIME
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import (
    TABLE_ARGS,
    created_at_column,
    encrypted_column,
    fk_column,
    pk_column,
    updated_at_column,
)


class StockInstrument(Base):
    __tablename__ = "stock_instruments"
    __table_args__ = (TABLE_ARGS,)

    id: Mapped[int] = pk_column()
    symbol: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    company_name: Mapped[str] = mapped_column(String(200), nullable=False)
    exchange: Mapped[str] = mapped_column(String(50), nullable=False)
    currency: Mapped[str] = mapped_column(CHAR(3), default="IDR", nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="ACTIVE", nullable=False)
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()


class StockLot(Base):
    __tablename__ = "stock_lots"
    __table_args__ = (TABLE_ARGS,)

    id: Mapped[int] = pk_column()
    user_id: Mapped[int] = fk_column("users.id")
    asset_id: Mapped[int] = fk_column("assets.id")
    instrument_id: Mapped[int] = fk_column("stock_instruments.id")
    quantity: Mapped[Decimal] = mapped_column(Numeric(24, 8), nullable=False)
    remaining_quantity: Mapped[Decimal] = mapped_column(Numeric(24, 8), nullable=False)
    cost_per_unit_encrypted: Mapped[bytes] = encrypted_column()
    total_cost_encrypted: Mapped[bytes] = encrypted_column()
    currency: Mapped[str] = mapped_column(CHAR(3), default="IDR", nullable=False)
    purchased_at: Mapped[datetime] = mapped_column(DATETIME(fsp=6), nullable=False)
    created_at: Mapped[datetime] = created_at_column()