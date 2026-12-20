# Catatan Keputusan Teknis

- Struktur `core/` memuat config, database, security, encryption, dependencies, exceptions, logging.
- Semua endpoint POST-only.
- Nominal uang: AES-256-GCM via `core/encryption.py` saja.
