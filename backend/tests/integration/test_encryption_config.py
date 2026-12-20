from decimal import Decimal

from app.core.encryption import build_aad, get_encryption_service


def test_env_key_works():
    svc = get_encryption_service()
    aad = build_aad(table="asset_prices", column="price", record_id=1)
    blob = svc.encrypt_decimal(Decimal("2150000.00"), aad)
    assert svc.decrypt_decimal(blob, aad) == Decimal("2150000.00")