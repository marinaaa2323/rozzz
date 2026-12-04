from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./booking.db"
    upload_directory: str = "uploads"
    max_upload_size: int = 5 * 1024 * 1024


settings = Settings()
