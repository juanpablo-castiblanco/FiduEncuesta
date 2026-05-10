"""Settings centralizados (Pydantic Settings + .env)."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración de la aplicación; valores por defecto aptos para desarrollo local."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "FiduEncuesta"
    debug: bool = False
    database_url: str = "sqlite:///./surveys.db"


settings = Settings()
