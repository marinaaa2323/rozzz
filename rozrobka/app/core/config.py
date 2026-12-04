from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "dev"
    database_url: str = "sqlite:///./booking.db"
    upload_directory: str = "uploads"
    max_upload_size: int = 5 * 1024 * 1024
    external_api_base_url: str = "https://api.frankfurter.app"
    external_api_timeout_seconds: float = 3.0
    external_cache_ttl_seconds: int = 300


settings = Settings()
