"""
Centralized financial encryption service (AES-256-GCM).

Envelope format (disimpan sebagai satu blob di kolom VARBINARY):

    [VERSION 1B][KEY_ID_LEN 1B][KEY_ID][NONCE 12B][CIPHERTEXT + AUTH_TAG 16B]

Header (version + key id) ikut menjadi AAD, ditambah konteks record
(table, column, record id, user id). Ciphertext tidak bisa dipindah ke
kolom/record/user lain tanpa terdeteksi.

Semua enkripsi uang di aplikasi WAJIB lewat modul ini.
"""

import base64
import json
import logging
import os
import re
from decimal import Decimal, InvalidOperation
from functools import lru_cache

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.core.config import settings
from app.core.exceptions import EncryptionError

logger = logging.getLogger(__name__)

ENVELOPE_VERSION = 1
NONCE_SIZE = 12
TAG_SIZE = 16
KEY_SIZE = 32
MAX_DIGITS = 30
_KEY_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,32}$")


# ---------------------------------------------------------------- helpers
def build_aad(
    *,
    table: str,
    column: str,
    record_id: int,
    user_id: int | None = None,
) -> bytes:
    """Konteks yang mengikat ciphertext ke lokasi datanya."""
    user_part = "none" if user_id is None else str(user_id)
    return f"table:{table}|column:{column}|record:{record_id}|user:{user_part}".encode()


def decimal_to_canonical(value: Decimal) -> str:
    """Decimal -> string konsisten. Float ditolak untuk menjaga presisi."""
    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise TypeError("Financial value must be Decimal")
    if not value.is_finite():
        raise ValueError("Financial value must be finite")
    if len(value.as_tuple().digits) > MAX_DIGITS:
        raise ValueError("Financial value has too many digits")
    return format(value, "f")


def _decode_key(raw: str) -> bytes:
    try:
        key = base64.b64decode(raw, validate=True)
    except Exception as exc:
        raise EncryptionError("Invalid encryption key configuration") from exc
    if len(key) != KEY_SIZE:
        raise EncryptionError("Encryption key must be 32 bytes (256-bit)")
    return key


# ---------------------------------------------------------------- service
class EncryptionService:
    def __init__(self, active_key_id: str, keys: dict[str, str]):
        if not _KEY_ID_PATTERN.match(active_key_id):
            raise EncryptionError("Invalid encryption key id")
        if active_key_id not in keys:
            raise EncryptionError("Active encryption key is not configured")

        self._active_key_id = active_key_id
        self._ciphers: dict[str, AESGCM] = {}
        for key_id, raw in keys.items():
            if not _KEY_ID_PATTERN.match(key_id):
                raise EncryptionError("Invalid encryption key id")
            self._ciphers[key_id] = AESGCM(_decode_key(raw))

    @property
    def active_key_id(self) -> str:
        return self._active_key_id

    # ---- bytes level (dipakai juga untuk attachment di Phase 6)
    def encrypt_bytes(self, plaintext: bytes, aad: bytes) -> bytes:
        key_id_bytes = self._active_key_id.encode("ascii")
        header = bytes([ENVELOPE_VERSION, len(key_id_bytes)]) + key_id_bytes
        nonce = os.urandom(NONCE_SIZE)  # random baru setiap enkripsi
        ciphertext = self._ciphers[self._active_key_id].encrypt(nonce, plaintext, header + aad)
        return header + nonce + ciphertext

    def decrypt_bytes(self, blob: bytes, aad: bytes) -> bytes:
        key_id, header, nonce, ciphertext = self._parse(blob)
        cipher = self._ciphers.get(key_id)
        if cipher is None:
            logger.error("Decryption failed: unknown key id")
            raise EncryptionError("Decryption failed")
        try:
            return cipher.decrypt(nonce, ciphertext, header + aad)
        except InvalidTag:
            # Data rusak / dimodifikasi / key salah / AAD tidak cocok
            logger.error("Decryption failed: authentication tag mismatch")
            raise EncryptionError("Decryption failed") from None

    # ---- Decimal level (uang)
    def encrypt_decimal(self, value: Decimal, aad: bytes) -> bytes:
        try:
            canonical = decimal_to_canonical(value)
        except (TypeError, ValueError) as exc:
            raise EncryptionError(f"Invalid financial value: {type(exc).__name__}") from None
        return self.encrypt_bytes(canonical.encode("ascii"), aad)

    def decrypt_decimal(self, blob: bytes, aad: bytes) -> Decimal:
        plaintext = self.decrypt_bytes(blob, aad)
        try:
            return Decimal(plaintext.decode("ascii"))
        except (InvalidOperation, UnicodeDecodeError):
            logger.error("Decryption failed: payload is not a valid decimal")
            raise EncryptionError("Decryption failed") from None

    # ---- key rotation
    def needs_rotation(self, blob: bytes) -> bool:
        key_id, _, _, _ = self._parse(blob)
        return key_id != self._active_key_id

    def reencrypt_decimal(self, blob: bytes, old_aad: bytes, new_aad: bytes | None = None) -> bytes:
        """Dekripsi dengan key lama, enkripsi ulang dengan key aktif."""
        value = self.decrypt_decimal(blob, old_aad)
        return self.encrypt_decimal(value, new_aad if new_aad is not None else old_aad)

    # ---- internal
    @staticmethod
    def _parse(blob: bytes) -> tuple[str, bytes, bytes, bytes]:
        try:
            if not isinstance(blob, (bytes, bytearray)) or len(blob) < 2:
                raise ValueError
            blob = bytes(blob)
            version, key_id_len = blob[0], blob[1]
            if version != ENVELOPE_VERSION:
                raise ValueError
            header_len = 2 + key_id_len
            if len(blob) < header_len + NONCE_SIZE + TAG_SIZE:
                raise ValueError
            key_id = blob[2:header_len].decode("ascii")
            header = blob[:header_len]
            nonce = blob[header_len : header_len + NONCE_SIZE]
            ciphertext = blob[header_len + NONCE_SIZE :]
            return key_id, header, nonce, ciphertext
        except (ValueError, UnicodeDecodeError):
            logger.error("Decryption failed: malformed envelope")
            raise EncryptionError("Decryption failed") from None


# ---------------------------------------------------------------- factory
@lru_cache
def get_encryption_service() -> EncryptionService:
    keys: dict[str, str] = {}
    if settings.app_encryption_old_keys:
        try:
            keys.update(json.loads(settings.app_encryption_old_keys))
        except json.JSONDecodeError as exc:
            raise EncryptionError("Invalid APP_ENCRYPTION_OLD_KEYS format") from exc
    keys[settings.app_encryption_key_id] = settings.app_encryption_key
    return EncryptionService(settings.app_encryption_key_id, keys)