from datetime import datetime
from decimal import Decimal

from sqlalchemy import CHAR, Numeric
from sqlalchemy.dialects.mysql import DATETIME
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TABLE_ARGS, created_at_column, encrypted_column, fk_column, pk_column


class AssetValuation(Base):
    __tablename__ = "asset_valuations"
    __table_args__ = (TABLE_ARGS,)

    id: Mapped[int] = pk_column()
    user_id: Mapped[int] = fk_column("users.id")
    asset_id: Mapped[int] = fk_column("assets.id")
    quantity: Mapped[Decimal] = mapped_column(Numeric(24, 8), nullable=False)
    market_price_encrypted: Mapped[bytes] = encrypted_column()
    total_value_encrypted: Mapped[bytes] = encrypted_column()
    currency: Mapped[str] = mapped_column(CHAR(3), default="IDR", nullable=False)
    valuation_date: Mapped[datetime] = mapped_column(DATETIME(fsp=6), index=True, nullable=False)
    created_at: Mapped[datetime] = created_at_column()