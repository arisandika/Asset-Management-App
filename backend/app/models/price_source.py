from datetime import datetime

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TABLE_ARGS, created_at_column, pk_column, updated_at_column


class PriceSource(Base):
    __tablename__ = "price_sources"
    __table_args__ = (TABLE_ARGS,)

    id: Mapped[int] = pk_column()
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    provider_code: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    base_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="ACTIVE", nullable=False)
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()