from datetime import datetime
from decimal import Decimal

from sqlalchemy import CHAR, Numeric, String, Text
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


class AssetTransaction(Base):
    __tablename__ = "asset_transactions"
    __table_args__ = (TABLE_ARGS,)

    id: Mapped[int] = pk_column()
    user_id: Mapped[int] = fk_column("users.id")
    asset_id: Mapped[int] = fk_column("assets.id")
    transaction_type: Mapped[str] = mapped_column(String(30), nullable=False)  # BUY/SELL/ADJUSTMENT
    quantity: Mapped[Decimal] = mapped_column(Numeric(24, 8), nullable=False)

    # Semua nominal uang = ciphertext
    amount_encrypted: Mapped[bytes] = encrypted_column()
    unit_price_encrypted: Mapped[bytes | None] = encrypted_column(nullable=True)
    fee_encrypted: Mapped[bytes | None] = encrypted_column(nullable=True)
    tax_encrypted: Mapped[bytes | None] = encrypted_column(nullable=True)

    currency: Mapped[str] = mapped_column(CHAR(3), default="IDR", nullable=False)
    transaction_date: Mapped[datetime] = mapped_column(DATETIME(fsp=6), index=True, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()