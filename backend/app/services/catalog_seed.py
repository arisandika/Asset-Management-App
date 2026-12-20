from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.asset_catalog import AssetCategory, AssetType, AssetUnit

# (slug, name, description)
CATEGORIES = [
    ("precious-metals", "Precious Metals", "Emas dan logam mulia lainnya"),
    ("stocks", "Stocks", "Saham"),
    ("cash", "Cash", "Uang tunai"),
    ("savings", "Savings", "Tabungan dan deposito"),
    ("other-assets", "Other Assets", "Aset lainnya"),
]

# (category_slug, slug, name, description)
TYPES = [
    ("precious-metals", "gold-bar", "Gold Bar", "Emas batangan"),
    ("precious-metals", "gold-jewelry", "Gold Jewelry", "Perhiasan emas"),
    ("precious-metals", "antam-gold", "Antam Gold", "Emas Antam"),
    ("stocks", "stock", "Stock", "Saham"),
    ("cash", "cash-on-hand", "Cash on Hand", "Uang tunai"),
    ("savings", "bank-deposit", "Bank Deposit", "Deposito bank"),
    ("savings", "savings-account", "Savings Account", "Rekening tabungan"),
    ("other-assets", "other-asset", "Other Asset", "Aset lainnya"),
]

# (name, symbol, precision)
UNITS = [
    ("Gram", "g", 4),
    ("Kilogram", "kg", 4),
    ("Lot", "lot", 0),
    ("Unit", "unit", 0),
    ("Piece", "pcs", 0),
]


def seed_catalog(db: Session) -> dict[str, int]:
    """Insert data katalog yang belum ada. Return jumlah baris baru per tabel."""
    created = {"categories": 0, "types": 0, "units": 0}

    categories: dict[str, AssetCategory] = {}
    for slug, name, description in CATEGORIES:
        row = db.scalar(select(AssetCategory).where(AssetCategory.slug == slug))
        if row is None:
            row = AssetCategory(slug=slug, name=name, description=description)
            db.add(row)
            db.flush()
            created["categories"] += 1
        categories[slug] = row

    for category_slug, slug, name, description in TYPES:
        row = db.scalar(select(AssetType).where(AssetType.slug == slug))
        if row is None:
            db.add(
                AssetType(
                    category_id=categories[category_slug].id,
                    slug=slug,
                    name=name,
                    description=description,
                )
            )
            created["types"] += 1

    for name, symbol, precision in UNITS:
        row = db.scalar(select(AssetUnit).where(AssetUnit.name == name))
        if row is None:
            db.add(AssetUnit(name=name, symbol=symbol, precision=precision))
            created["units"] += 1

    db.commit()
    return created