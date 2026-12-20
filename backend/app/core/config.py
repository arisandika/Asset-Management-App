from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Personal Asset Management"
    app_env: str = "development"

    database_url: str = "mysql+pymysql://root:password@localhost:3306/personal_asset"

    # Encryption (key TIDAK boleh di database / git)
    app_encryption_key: str = ""
    app_encryption_key_id: str = "key_v1"
    # Opsional, JSON: {"key_v1": "base64..."} untuk membaca data lama saat rotasi
    app_encryption_old_keys: str = ""

    session_cookie_name: str = "pam_session"
    session_ttl_hours: int = 24 * 7

    max_upload_size_mb: int = 5

    session_cookie_secure: bool = False  # WAJIB True di production (HTTPS)
    session_cookie_samesite: str = "lax"
    csrf_cookie_name: str = "pam_csrf"
    csrf_header_name: str = "X-CSRF-Token"

settings = Settings()
