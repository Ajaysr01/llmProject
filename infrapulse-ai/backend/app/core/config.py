import os
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    # API
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-120b"

    # Database
    database_url: str = "sqlite:///./infrapulse.db"

    # Storage
    chroma_path: str = "./storage/chroma"
    upload_dir: str = "./storage/uploads"
    max_upload_size_mb: int = 50

    # CORS
    frontend_url: str = "http://localhost:5173"

    class Config:
        env_file = ".env"
        extra = "ignore"

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


settings = Settings()

# Ensure storage directories exist
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
Path(settings.chroma_path).mkdir(parents=True, exist_ok=True)
