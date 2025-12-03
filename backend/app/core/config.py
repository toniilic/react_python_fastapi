from functools import lru_cache
from typing import List, Optional

from pydantic import AnyHttpUrl
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "SaaS Billing API"

    # Security
    JWT_SECRET_KEY: str = "change-me"  # In real deployments, override via env
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://app:app@localhost:5432/saas_app"

    # CORS
    CORS_ORIGINS: List[AnyHttpUrl] = []

    # Frontend base URL (for Stripe redirects)
    FRONTEND_BASE_URL: Optional[AnyHttpUrl] = None

    # Stripe
    STRIPE_API_KEY: str = "sk_test_change_me"
    STRIPE_WEBHOOK_SECRET: str = "whsec_change_me"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
