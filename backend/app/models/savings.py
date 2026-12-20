from datetime import date, datetime

from sqlalchemy import CHAR, Date, String, Text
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


class SavingsGoal(Base):
    __tablename__ = "savings_goals"
    __table_args__ = (TABLE_ARGS,)

    id: Mapped[int] = pk_column()
    user_id: Mapped[int] = fk_column("users.id")
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    target_amount_encrypted: Mapped[bytes] = encrypted_column()
    currency: Mapped[str] = mapped_column(CHAR(3), default="IDR", nullable=False)
    target_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="ACTIVE", nullable=False)
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()


class SavingsTransaction(Base):
    __tablename__ = "savings_transactions"
    __table_args__ = (TABLE_ARGS,)

    id: Mapped[int] = pk_column()
    user_id: Mapped[int] = fk_column("users.id")
    goal_id: Mapped[int | None] = fk_column("savings_goals.id", nullable=True)
    transaction_type: Mapped[str] = mapped_column(String(30), nullable=False)  # DEPOSIT/WITHDRAW
    amount_encrypted: Mapped[bytes] = encrypted_column()
    currency: Mapped[str] = mapped_column(CHAR(3), default="IDR", nullable=False)
    transaction_date: Mapped[datetime] = mapped_column(DATETIME(fsp=6), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = created_at_column()