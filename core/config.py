"""
Application configuration loaded from environment variables.

All settings live in one place. Modules access them via `from core.config import settings`.
Pydantic validates types and provides sensible defaults.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ----- Application -----
    app_name: str = "Kyzen Automation"
    app_env: Literal["local", "staging", "production"] = "local"
    debug: bool = True
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    secret_key: str = Field(default="dev-secret-change-in-production", min_length=16)
    api_v1_prefix: str = "/api/v1"

    # ----- Server -----
    host: str = "127.0.0.1"
    port: int = 8000

    # ----- Database -----
    database_url: str = "sqlite:///./data/kyzen_local.db"
    database_pool_size: int = 5
    database_max_overflow: int = 10
    database_echo: bool = False

    # ----- Redis -----
    redis_mode: Literal["fake", "real"] = "fake"
    redis_url: str = "redis://localhost:6379/0"

    # ----- Module flags -----
    module_tenants: bool = True
    module_auth: bool = True
    module_client_manager: bool = True
    module_deadline_engine: bool = False
    module_whatsapp: bool = False
    module_ai_brain: bool = False
    module_document_vault: bool = False
    module_local_vault: bool = True
    module_billing: bool = False

    # ----- Local Vault -----
    # Root directory on the CA's PC where uploaded documents land.
    # Defaults to ./data/vault relative to the project. Subfolders are created
    # per tenant / client / FY / category — see modules/local_vault/service.py.
    local_vault_root: str = "./data/vault"
    # Maximum upload size in bytes (default 50 MB). Anything larger is rejected.
    local_vault_max_upload_bytes: int = 50 * 1024 * 1024

    # ----- WhatsApp -----
    evolution_api_url: str = ""
    evolution_api_key: str = ""
    whatsapp_provider: Literal["mock", "evolution", "meta"] = "mock"
    meta_phone_number_id: str = ""
    meta_access_token: str = ""
    meta_verify_token: str = ""

    # ----- AI -----
    anthropic_api_key: str = ""
    claude_model_fast: str = "claude-haiku-4-5-20251001"
    claude_model_smart: str = "claude-sonnet-4-6"

    # ----- Google Drive -----
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/v1/documents/oauth/callback"

    # ----- Razorpay -----
    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""
    razorpay_webhook_secret: str = ""

    # ----- JWT -----
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60
    jwt_refresh_token_expire_days: int = 30

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        if not v:
            raise ValueError("DATABASE_URL is required")
        return v

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def is_local(self) -> bool:
        return self.app_env == "local"

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton — call once, reuse everywhere."""
    return Settings()


settings = get_settings()
