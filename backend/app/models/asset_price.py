from datetime import datetime

from sqlalchemy import CHAR, String
from sqlalchemy.dialects.mysql import DATETIME
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TABLE_ARGS, created_at_column, encrypted_column, fk_column, pk_column


class AssetPrice(Base):
    __tablename__ = "asset_prices"
    __table_args__ = (TABLE_ARGS,)

    id: Mapped[int] = pk_column()
    asset_type_id: Mapped[int] = fk_column("asset_types.id")
    source_id: Mapped[int | None] = fk_column("price_sources.id", nullable=True)
    price_type: Mapped[str] = mapped_column(String(30), index=True, nullable=False)  # MARKET/BUY/SELL/BUYBACK
    price_encrypted: Mapped[bytes] = encrypted_column()
    currency: Mapped[str] = mapped_column(CHAR(3), default="IDR", nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DATETIME(fsp=6), index=True, nullable=False)
    created_at: Mapped[datetime] = created_at_column()