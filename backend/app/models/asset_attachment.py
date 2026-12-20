from datetime import datetime

from sqlalchemy import CHAR, String
from sqlalchemy.dialects.mysql import BIGINT, LONGTEXT
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import (
    TABLE_ARGS,
    created_at_column,
    fk_column,
    pk_column,
    updated_at_column,
)


class AssetAttachment(Base):
    __tablename__ = "asset_attachments"
    __table_args__ = (TABLE_ARGS,)

    id: Mapped[int] = pk_column()
    user_id: Mapped[int] = fk_column("users.id")
    asset_id: Mapped[int] = fk_column("assets.id")
    asset_transaction_id: Mapped[int | None] = fk_column("asset_transactions.id", nullable=True)
    attachment_type: Mapped[str] = mapped_column(String(40), index=True, nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size: Mapped[int] = mapped_column(BIGINT(unsigned=True), nullable=False)
    file_sha256: Mapped[str] = mapped_column(CHAR(64), nullable=False)

    # Isi = Base64 dari ENCRYPTED payload (bukan gambar mentah). Tidak di-load kecuali diminta.
    image_base64: Mapped[str] = mapped_column(LONGTEXT, nullable=False, deferred=True)

    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = updated_at_column()