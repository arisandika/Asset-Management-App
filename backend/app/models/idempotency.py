from datetime import datetime

from sqlalchemy import CHAR, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TABLE_ARGS, created_at_column, fk_column, pk_column


class AssetTransactionIdempotency(Base):
    __tablename__ = "asset_transaction_idempotency"
    __table_args__ = (
        UniqueConstraint("user_id", "idempotency_key", name="uq_idempotency_user_key"),
        TABLE_ARGS,
    )

    id: Mapped[int] = pk_column()
    user_id: Mapped[int] = fk_column("users.id", ondelete="CASCADE")
    idempotency_key: Mapped[str] = mapped_column(String(100), nullable=False)
    request_hash: Mapped[str] = mapped_column(CHAR(64), nullable=False)
    created_at: Mapped[datetime] = created_at_column()