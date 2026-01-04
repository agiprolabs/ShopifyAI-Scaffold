"""
Core configuration for the Shopify App Scaffold.
"""

import secrets
from typing import List, Optional, Union

from pydantic import AnyHttpUrl, field_validator, ValidationInfo
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    """

    # Application
    environment: str = "development"
    debug: bool = True
    secret_key: str = secrets.token_urlsafe(32)
    api_v1_str: str = "/api/v1"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # Database
    database_url: str = "sqlite:///./shopify_app.db"

    # Shopify (handled by CLI)
    app_url: str = "http://localhost:8000"
    encryption_key: str = ""  # 32-byte key for encrypting tokens

    # AI (Claude)
    claude_api_key: str = ""
    claude_model: str = "claude-3-sonnet-20240229"

    # CORS
    cors_origins: List[AnyHttpUrl] = []

    @field_validator("cors_origins", mode="before")
    @classmethod
    def assemble_cors_origins(
        cls, v: Union[str, List[str]]
    ) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    @property
    def cors_origins_list(self) -> List[str]:
        return [str(origin) for origin in self.cors_origins]

    # Sentry
    sentry_dsn: Optional[str] = None
    sentry_environment: str = "development"
    sentry_traces_sample_rate: float = 1.0
    sentry_profiles_sample_rate: float = 1.0

    # Security
    access_token_expire_minutes: int = 60 * 24 * 8  # 8 days

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()