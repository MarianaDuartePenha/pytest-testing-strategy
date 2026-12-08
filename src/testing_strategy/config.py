"""Configuração por ambiente."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="LOJA01_PRICING_", env_file=".env", extra="ignore"
    )

    database_path: str = ":memory:"
    app_name: str = "loja_01 Pricing API"
