import base64
import os
from decimal import Decimal

import pytest

from app.core.encryption import EncryptionService, build_aad
from app.core.exceptions import EncryptionError


def new_key() -> str:
    return base64.b64encode(os.urandom(32)).decode()


@pytest.fixture
def key_v1():
    return new_key()


@pytest.fixture
def svc(key_v1):
    return EncryptionService("key_v1", {"key_v1": key_v1})


AAD = build_aad(table="asset_transactions", column="amount", record_id=1001, user_id=20)


def test_roundtrip_preserves_exact_value(svc):
    value = Decimal("1500000.00")
    blob = svc.encrypt_decimal(value, AAD)
    result = svc.decrypt_decimal(blob, AAD)
    assert result == value
    assert str(result) == "1500000.00"


def test_plaintext_not_in_ciphertext(svc):
    blob = svc.encrypt_decimal(Decimal("1500000.00"), AAD)
    assert b"1500000" not in blob


def test_same_value_gives_different_ciphertext(svc):
    a = svc.encrypt_decimal(Decimal("100"), AAD)
    b = svc.encrypt_decimal(Decimal("100"), AAD)
    assert a != b


def test_tampered_ciphertext_fails(svc):
    blob = bytearray(svc.encrypt_decimal(Decimal("100"), AAD))
    blob[-1] ^= 0x01
    with pytest.raises(EncryptionError):
        svc.decrypt_decimal(bytes(blob), AAD)


def test_wrong_key_fails(svc):
    blob = svc.encrypt_decimal(Decimal("100"), AAD)
    other = EncryptionService("key_v1", {"key_v1": new_key()})
    with pytest.raises(EncryptionError):
        other.decrypt_decimal(blob, AAD)


def test_wrong_aad_fails(svc):
    blob = svc.encrypt_decimal(Decimal("100"), AAD)
    for aad in (
        build_aad(table="asset_transactions", column="amount", record_id=1002, user_id=20),
        build_aad(table="asset_transactions", column="fee", record_id=1001, user_id=20),
        build_aad(table="asset_transactions", column="amount", record_id=1001, user_id=21),
    ):
        with pytest.raises(EncryptionError):
            svc.decrypt_decimal(blob, aad)


def test_key_rotation(key_v1):
    old = EncryptionService("key_v1", {"key_v1": key_v1})
    blob_v1 = old.encrypt_decimal(Decimal("250000.50"), AAD)

    key_v2 = new_key()
    new = EncryptionService("key_v2", {"key_v1": key_v1, "key_v2": key_v2})

    assert new.decrypt_decimal(blob_v1, AAD) == Decimal("250000.50")  # key lama masih terbaca
    assert new.needs_rotation(blob_v1) is True

    blob_v2 = new.reencrypt_decimal(blob_v1, AAD)
    assert new.needs_rotation(blob_v2) is False
    assert new.decrypt_decimal(blob_v2, AAD) == Decimal("250000.50")

    only_v2 = EncryptionService("key_v2", {"key_v2": key_v2})
    assert only_v2.decrypt_decimal(blob_v2, AAD) == Decimal("250000.50")
    with pytest.raises(EncryptionError):  # key lama sudah dihapus -> blob lama tak terbaca
        only_v2.decrypt_decimal(blob_v1, AAD)


def test_float_is_rejected(svc):
    with pytest.raises(EncryptionError):
        svc.encrypt_decimal(1500000.0, AAD)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [Decimal("NaN"), Decimal("Infinity")])
def test_non_finite_rejected(svc, bad):
    with pytest.raises(EncryptionError):
        svc.encrypt_decimal(bad, AAD)


@pytest.mark.parametrize("blob", [b"", b"\x01", b"\x02\x06key_v1", b"garbage" * 5])
def test_malformed_envelope_rejected(svc, blob):
    with pytest.raises(EncryptionError):
        svc.decrypt_decimal(blob, AAD)


def test_envelope_fits_varbinary_512(svc):
    blob = svc.encrypt_decimal(Decimal("9" * 20 + "." + "9" * 8), AAD)
    assert len(blob) < 512


def test_invalid_key_length_rejected():
    short = base64.b64encode(os.urandom(16)).decode()
    with pytest.raises(EncryptionError):
        EncryptionService("key_v1", {"key_v1": short})


def test_bytes_roundtrip_for_attachments(svc):
    aad = build_aad(table="asset_attachments", column="image_base64", record_id=1, user_id=20)
    data = os.urandom(10_000)
    assert svc.decrypt_bytes(svc.encrypt_bytes(data, aad), aad) == data