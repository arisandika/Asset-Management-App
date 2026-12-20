from datetime import datetime, timezone

from sqlalchemy import VARBINARY, ForeignKey
from sqlalchemy.dialects.mysql import BIGINT, DATETIME
from sqlalchemy.orm import mapped_column

TABLE_ARGS = {
    "mysql_engine": "InnoDB",
    "mysql_charset": "utf8mb4",
    "mysql_collate": "utf8mb4_unicode_ci",
}


def utcnow() -> datetime:
    """Waktu UTC (naive) untuk kolom DATETIME(6)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def pk_column():
    return mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)


def fk_column(target: str, *, nullable: bool = False, ondelete: str = "RESTRICT"):
    return mapped_column(
        BIGINT(unsigned=True),
        ForeignKey(target, ondelete=ondelete),
        nullable=nullable,
        index=True,
    )


def encrypted_column(*, nullable: bool = False):
    """Kolom nominal uang: hanya boleh berisi ciphertext (AES-256-GCM envelope)."""
    return mapped_column(VARBINARY(512), nullable=nullable)


def created_at_column():
    return mapped_column(DATETIME(fsp=6), default=utcnow, nullable=False)


def updated_at_column():
    return mapped_column(DATETIME(fsp=6), default=utcnow, onupdate=utcnow, nullable=False)