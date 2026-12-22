import os
import secrets


MIN_SECRET_KEY_BYTES = 32


def _secret_key_for_environment(environ=None):
    """Return a safe signing key, refusing weak or missing production secrets."""
    source = os.environ if environ is None else environ
    environment = source.get("NEXRA_ENV", "development").strip().lower()
    configured = source.get("SECRET_KEY")

    if environment in {"production", "prod"}:
        if not configured:
            raise RuntimeError("SECRET_KEY must be configured in production.")
        if configured == "nexra-dev-secret":
            raise RuntimeError("The development SECRET_KEY is forbidden in production.")
        if len(configured.encode("utf-8")) < MIN_SECRET_KEY_BYTES:
            raise RuntimeError("Production SECRET_KEY must contain at least 32 UTF-8 bytes.")
        return configured

    # Development gets a process-local random key, never a predictable shared default.
    return configured or secrets.token_urlsafe(48)


class Config:
    APP_NAME = os.getenv("APP_NAME", "NEXRA_V16000")
    APP_ENV = os.getenv("NEXRA_ENV", "development").strip().lower()
    DB_PATH = os.getenv("DB_PATH", "nexra_v16000.db")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    SECRET_KEY = _secret_key_for_environment()
    TRADINGVIEW_WEBHOOK_SECRET = os.getenv("TRADINGVIEW_WEBHOOK_SECRET")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./nexra_v16000.db")
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")


settings = Config()
